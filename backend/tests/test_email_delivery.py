import secrets
from app.schemas.auth import UserRegisterRequest, UserLoginRequest
from app.services.auth_service import AuthService
from app.services.email_service import email_service


def test_unavailable_email_is_reported_during_registration_and_login(db_session, monkeypatch):
    monkeypatch.setattr(email_service, "send_verification_email", lambda *_: False)
    suffix = secrets.token_hex(4)
    email = f"delivery-{suffix}@example.com"
    password = secrets.token_urlsafe(18)
    service = AuthService(db_session)
    registered = service.register(UserRegisterRequest(
        full_name="Delivery Test", email=email, username=f"delivery-{suffix}",
        password=password, confirm_password=password
    ))
    assert registered.requires_verification
    assert registered.email_delivery_succeeded is False
    assert "unavailable" in registered.message.lower()
    logged_in = service.login(UserLoginRequest(identifier=email, password=password))
    assert logged_in.requires_verification and logged_in.token is None
    assert logged_in.email_delivery_succeeded is False


def test_successful_delivery_is_reported(db_session, monkeypatch):
    monkeypatch.setattr(email_service, "send_verification_email", lambda *_: True)
    suffix = secrets.token_hex(4)
    password = secrets.token_urlsafe(18)
    result = AuthService(db_session).register(UserRegisterRequest(
        full_name="Delivery Test", email=f"delivery-{suffix}@example.com",
        username=f"delivery-{suffix}", password=password, confirm_password=password
    ))
    assert result.requires_verification and result.email_delivery_succeeded is True
