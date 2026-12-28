from datetime import datetime, timedelta, timezone
import hashlib
import secrets
from fastapi import HTTPException
import pytest

from app.core.security import create_access_token
from app.models.user import User, Session, PasswordResetToken
from app.repositories.user_repo import UserRepository
from app.repositories.repair_repo import RepairRepository
from app.services.auth_service import AuthService
from app.schemas.auth import UserLoginRequest
from app.integrations.gemini_service import GeminiService, redact_sensitive
from app.core.config import settings


def headers():
    return {"Authorization": f"Bearer {create_access_token('test@reaper.ai', 'usr-test-01')}"}


def test_verified_account_cannot_authenticate_through_email_verification(client):
    response = client.post("/api/v1/auth/verify-email", json={"email": "test@reaper.ai", "code": "000000"})
    assert response.status_code == 400
    assert "token" not in response.json()


def test_reset_token_is_bound_to_its_owner(db_session):
    owner = UserRepository(db_session).get_by_id("usr-test-01")
    another = UserRepository(db_session).get_by_email("archi@reaper.ai")
    if another is None:
        another = UserRepository(db_session).create("reset-other@example.com", "unused-fixture", "Other account")
    token = secrets.token_urlsafe(32)
    digest = hashlib.sha256(token.encode()).hexdigest()
    record = UserRepository(db_session).create_reset_token(owner.id, digest, datetime.now(timezone.utc)+timedelta(minutes=5))
    original_hash = another.hashed_password
    with pytest.raises(HTTPException):
        AuthService(db_session).reset_password(another.email, token, "A-new-test-password!")
    db_session.refresh(record)
    assert record.used_at is None
    db_session.refresh(another)
    assert another.hashed_password == original_hash


def test_refresh_token_storage_and_single_use(db_session):
    service = AuthService(db_session)
    user = UserRepository(db_session).get_by_id("usr-test-01")
    raw = service._create_session(user)
    session = UserRepository(db_session).get_session_by_token(raw)
    assert session.refresh_token.startswith("sha256:")
    assert session.refresh_token != raw
    new = service.refresh_access_token(raw)
    assert new.refresh_token != raw
    with pytest.raises(HTTPException):
        service.refresh_access_token(raw)


def test_system_telemetry_is_authenticated_and_user_scoped(client, db_session, monkeypatch):
    other = UserRepository(db_session).get_by_email("security-other@example.com")
    if other is None:
        other = UserRepository(db_session).create("security-other@example.com", "unused-fixture", "Other")
    RepairRepository(db_session).create_repair("secret-other-project", user_id=other.id)
    for route in ("/api/v1/status", "/api/v1/system/status", "/api/v1/agents/status", "/api/v1/system/agents"):
        assert client.get(route).status_code == 401
    own = client.get("/api/status", headers=headers()).json()
    assert own["active_tasks"] == 0
    public_telemetry = client.get("/api/agents/status", headers=headers())
    assert public_telemetry.status_code == 200
    data = public_telemetry.json()
    assert "provider" not in data and "model" not in data
    assert "gemini" not in public_telemetry.text.lower()
    assert "reasoning_configured" in data


def test_validation_error_does_not_echo_credentials(client):
    sensitive = "credential-redaction-fixture-" * 7
    res = client.post("/api/v1/auth/login", json={"identifier": "test@reaper.ai", "password": sensitive})
    assert res.status_code == 422
    assert sensitive not in res.text
    assert res.headers["cache-control"] == "no-store"
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["referrer-policy"] == "no-referrer"
    assert res.headers["x-frame-options"] == "DENY"


def test_assisted_request_sends_key_only_in_header_and_redacts(monkeypatch):
    service = GeminiService()
    fixture = "fixture-key-not-a-real-credential"
    service.api_key = fixture
    monkeypatch.setattr(settings, "GEMINI_API_KEY", fixture)
    observed = {}
    class FakeResponse:
        status_code = 200
        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "ok"}]}}]}
    class FakeClient:
        def __init__(self, **kw): observed.update(kw)
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def post(self, url, json):
            observed.update(url=url, payload=json)
            return FakeResponse()
    monkeypatch.setattr("app.integrations.gemini_service.httpx.Client", FakeClient)
    assert service.generate_content("API_KEY=" + fixture) == "ok"
    assert fixture not in observed["url"]
    assert fixture not in str(observed["payload"])
    assert observed["headers"]["x-goog-api-key"] == fixture
