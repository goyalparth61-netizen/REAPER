from fastapi import APIRouter, Depends, Request, Header
from typing import Optional
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.auth_service import AuthService
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    VerifyEmailRequest,
    ResendVerificationRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    UserProfileResponse,
    AuthActionResponse,
    ChangePasswordRequest
)
from app.security.rate_limiter import check_auth_rate_limit

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthActionResponse, dependencies=[Depends(check_auth_rate_limit)])
def register(req: UserRegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.register(req)


# Alias for frontend /api/auth/signup
@router.post("/signup", response_model=AuthActionResponse, dependencies=[Depends(check_auth_rate_limit)])
def signup(req: UserRegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.register(req)


@router.post("/login", response_model=AuthActionResponse, dependencies=[Depends(check_auth_rate_limit)])
def login(req: UserLoginRequest, request: Request, db: Session = Depends(get_db)):
    service = AuthService(db)
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    return service.login(req, ip=ip, user_agent=ua)


@router.post("/refresh", response_model=TokenResponse, dependencies=[Depends(check_auth_rate_limit)])
def refresh(req: RefreshTokenRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.refresh_access_token(req.refresh_token)


@router.post("/verify-email", response_model=AuthActionResponse, dependencies=[Depends(check_auth_rate_limit)])
def verify_email(req: VerifyEmailRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.verify_email(req.email, req.code)


@router.post("/resend-verification", response_model=AuthActionResponse, dependencies=[Depends(check_auth_rate_limit)])
def resend_verification(req: ResendVerificationRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.resend_verification(req.email)


@router.post("/forgot-password", response_model=AuthActionResponse, dependencies=[Depends(check_auth_rate_limit)])
def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.forgot_password(req.email)


@router.post("/reset-password", response_model=AuthActionResponse, dependencies=[Depends(check_auth_rate_limit)])
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.reset_password(req.email, req.token, req.new_password)


@router.get("/me", response_model=UserProfileResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        role=current_user.role,
        is_verified=current_user.is_verified,
        created_at=current_user.created_at
    )


@router.post("/change-password", response_model=AuthActionResponse)
def change_password(req: ChangePasswordRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return AuthService(db).change_password(current_user, req.current_password, req.new_password)


@router.post("/logout")
def logout(req: Optional[RefreshTokenRequest] = None, authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    service = AuthService(db)
    token = req.refresh_token if req else (authorization.split(" ")[1] if authorization and authorization.startswith("Bearer ") else None)
    return service.logout(token)
