from datetime import datetime, timezone, timedelta

from app.core.security import create_access_token, hash_password
from app.models.user import User
from app.repositories.repository_repo import RepositoryRepository
from app.repositories.repair_repo import RepairRepository


def test_private_endpoints_require_authentication(client):
    assert client.get("/api/repositories").status_code == 401
    assert client.get("/api/repairs").status_code == 401
    assert client.get("/api/v1/reports").status_code == 401
    assert client.get("/api/v1/dashboard/stats").status_code == 401


def test_user_cannot_read_or_remove_another_users_records(client, db_session):
    other = User(
        id="usr-ownership-other",
        email="other-ownership@reaper.ai",
        username="other-ownership",
        full_name="Other User",
        hashed_password=hash_password("OtherPassword123!"),
        is_active=True,
        is_verified=True,
    )
    db_session.add(other)
    db_session.commit()
    repo = RepositoryRepository(db_session).create(
        user_id=other.id,
        name="private-repo",
        owner="other",
    )
    repair = RepairRepository(db_session).create_repair(
        repo_name=repo.full_name,
        user_id=other.id,
        repository_id=repo.id,
    )

    token = create_access_token("test@reaper.ai", "usr-test-01")
    headers = {"Authorization": f"Bearer {token}"}

    assert client.get("/api/repositories", headers=headers).json() == []
    assert client.get(f"/api/v1/repositories/{repo.id}", headers=headers).status_code == 404
    assert client.delete(f"/api/repositories/{repo.id}", headers=headers).status_code == 404
    assert client.get(f"/api/v1/repairs/{repair.id}", headers=headers).status_code == 404
