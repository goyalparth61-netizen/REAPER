from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database.session import get_db
from app.repositories.repository_repo import RepositoryRepository
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.repository import RepositoryResponse, RepositoryCreateRequest

router = APIRouter(prefix="/repositories", tags=["Repositories"])


@router.get("", response_model=List[RepositoryResponse])
def list_repositories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo_db = RepositoryRepository(db)
    return repo_db.list_by_user(current_user.id)


@router.post("", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
def create_repository(
    req: RepositoryCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo_db = RepositoryRepository(db)
    user_id = current_user.id

    created = repo_db.create(
        user_id=user_id,
        name=req.name,
        owner=req.owner,
        default_branch=req.default_branch or "main",
        language=req.language or "Python",
        description=req.description,
        is_private=bool(req.is_private),
        is_demo=bool(req.is_demo)
    )
    return created


@router.get("/{repository_id}", response_model=RepositoryResponse)
def get_repository(repository_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    repo_db = RepositoryRepository(db)
    repo = repo_db.get_by_id(repository_id, user_id=current_user.id)
    if not repo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Repository not found.")
    return repo


@router.delete("/{repository_id}")
def delete_repository(repository_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    repo_db = RepositoryRepository(db)
    success = repo_db.delete(repository_id, user_id=current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Repository not found.")
    return {"success": True, "message": "Repository removed."}
