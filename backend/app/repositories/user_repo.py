from typing import Optional, List
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import hashlib

from app.models.user import User, Session as UserSession, VerificationToken, PasswordResetToken


def refresh_token_digest(token: str) -> str:
    return "sha256:" + hashlib.sha256(token.encode("utf-8")).hexdigest()


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: str) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email.strip().lower()).first()

    def get_by_username(self, username: str) -> Optional[User]:
        return self.db.query(User).filter(User.username == username.strip().lower()).first()

    def get_by_identifier(self, identifier: str) -> Optional[User]:
        value = identifier.strip().lower()
        return self.db.query(User).filter((User.email == value) | (User.username == value)).first()

    def create(self, email: str, hashed_password: str, full_name: str, is_verified: bool = False, username: Optional[str] = None) -> User:
        user = User(
            email=email.strip().lower(),
            username=username.strip().lower() if username else None,
            hashed_password=hashed_password,
            full_name=full_name.strip(),
            is_verified=is_verified
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def set_verified(self, user: User) -> User:
        user.is_verified = True
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_password(self, user: User, hashed_password: str) -> User:
        user.hashed_password = hashed_password
        self.db.commit()
        self.db.refresh(user)
        return user

    # Verification tokens
    def create_verification_code(self, user_id: str, email: str, code: str, expires_at: datetime) -> VerificationToken:
        self.db.query(VerificationToken).filter(VerificationToken.user_id == user_id, VerificationToken.used_at.is_(None)).update({"used_at": datetime.now(timezone.utc)}, synchronize_session=False)
        token = VerificationToken(
            user_id=user_id,
            email=email.strip().lower(),
            code=code,
            expires_at=expires_at
        )
        self.db.add(token)
        self.db.commit()
        self.db.refresh(token)
        return token

    def get_valid_verification_code(self, email: str, code: str) -> Optional[VerificationToken]:
        now = datetime.now(timezone.utc)
        return self.db.query(VerificationToken).filter(
            VerificationToken.email == email.strip().lower(),
            VerificationToken.code == code.strip(),
            VerificationToken.used_at.is_(None),
            VerificationToken.expires_at > now
        ).first()

    def mark_verification_code_used(self, token: VerificationToken):
        updated = self.db.query(VerificationToken).filter(VerificationToken.id == token.id, VerificationToken.used_at.is_(None), VerificationToken.expires_at > datetime.now(timezone.utc)).update({"used_at": datetime.now(timezone.utc)}, synchronize_session=False)
        self.db.commit()
        return updated == 1

    # Password reset tokens
    def create_reset_token(self, user_id: str, token_hash: str, expires_at: datetime) -> PasswordResetToken:
        self.db.query(PasswordResetToken).filter(PasswordResetToken.user_id == user_id, PasswordResetToken.used_at.is_(None)).update({"used_at": datetime.now(timezone.utc)}, synchronize_session=False)
        token = PasswordResetToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at
        )
        self.db.add(token)
        self.db.commit()
        self.db.refresh(token)
        return token

    def get_valid_reset_token(self, token_hash: str) -> Optional[PasswordResetToken]:
        now = datetime.now(timezone.utc)
        return self.db.query(PasswordResetToken).filter(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.expires_at > now
        ).first()

    def mark_reset_token_used(self, token: PasswordResetToken):
        updated = self.db.query(PasswordResetToken).filter(PasswordResetToken.id == token.id, PasswordResetToken.used_at.is_(None), PasswordResetToken.expires_at > datetime.now(timezone.utc)).update({"used_at": datetime.now(timezone.utc)}, synchronize_session=False)
        self.db.commit()
        return updated == 1

    # Sessions
    def create_session(self, user_id: str, refresh_token: str, expires_at: datetime, ip: Optional[str] = None, user_agent: Optional[str] = None) -> UserSession:
        session = UserSession(
            user_id=user_id,
            refresh_token=refresh_token_digest(refresh_token),
            expires_at=expires_at,
            ip_address=ip,
            user_agent=user_agent
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def get_session_by_token(self, refresh_token: str) -> Optional[UserSession]:
        now = datetime.now(timezone.utc)
        return self.db.query(UserSession).filter(
            UserSession.refresh_token == refresh_token_digest(refresh_token),
            UserSession.is_revoked.is_(False),
            UserSession.expires_at > now
        ).first()

    def revoke_session(self, refresh_token: str) -> bool:
        updated = self.db.query(UserSession).filter(
            UserSession.refresh_token == refresh_token_digest(refresh_token),
            UserSession.is_revoked.is_(False),
            UserSession.expires_at > datetime.now(timezone.utc),
        ).update({"is_revoked": True}, synchronize_session=False)
        self.db.commit()
        return updated == 1

    def revoke_all_user_sessions(self, user_id: str):
        self.db.query(UserSession).filter(UserSession.user_id == user_id).update({"is_revoked": True}, synchronize_session=False)
        self.db.commit()
