import hashlib
import secrets
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import delete, insert, select
from sqlalchemy.exc import IntegrityError

from src.config.database import SessionLocal
from src.config.tables import now, user_sessions, users

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Parolayı güvenli bir hash'e dönüştürür."""
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Girilen parolayı kayıtlı hash ile doğrular."""
    return password_hash.verify(password, hashed_password)


def create_user(full_name: str, email: str, password: str) -> dict:
    """Yeni müşteri hesabı oluşturur."""
    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name:
        raise ValueError("Full name cannot be empty.")

    if len(password) < 8:
        raise ValueError("The password must be at least 8 characters.")

    values = {"full_name": full_name, "email": email}

    try:
        with SessionLocal.begin() as db:
            user_id = db.execute(insert(users).values(
                **values, password_hash=hash_password(password),
            )).inserted_primary_key[0]
    except IntegrityError as exc:
        raise ValueError("This email address is already registered.") from exc

    return {"user_id": user_id, **values}


def authenticate_user(email: str, password: str):
    """E-posta ve parola doğruysa kullanıcı bilgilerini döndürür."""
    with SessionLocal() as db:
        user = db.execute(
            select(users).where(users.c.email == email.strip().lower())
        ).mappings().first()

    if user is None or not verify_password(password, user["password_hash"]):
        return None

    return {
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "email": user["email"],
    }


# ---------------------------------------------------------
# OTURUM
# ---------------------------------------------------------
SESSION_HOURS = 8
bearer = HTTPBearer(auto_error=False)


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(user_id) -> str:
    """Yeni oturum açar. Anahtar yalnızca burada döner, özeti saklanır."""
    token = secrets.token_urlsafe(32)

    with SessionLocal.begin() as db:
        db.execute(delete(user_sessions).where(user_sessions.c.expires_at < now()))
        db.execute(insert(user_sessions).values(
            token_hash=_hash_token(token),
            user_id=user_id,
            expires_at=now() + timedelta(hours=SESSION_HOURS),
        ))

    return token


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    """İsteği yapan kullanıcı. Oturum yoksa veya süresi dolduysa 401 verir."""
    user = None

    if credentials:
        with SessionLocal() as db:
            user = db.execute(
                select(users.c.user_id, users.c.full_name, users.c.email)
                .join(user_sessions, user_sessions.c.user_id == users.c.user_id)
                .where(
                    user_sessions.c.token_hash == _hash_token(credentials.credentials),
                    user_sessions.c.expires_at > now(),
                )
            ).mappings().first()

    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Please sign in.")

    return dict(user)


# ---------------------------------------------------------
# API
# ---------------------------------------------------------
router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(request: RegisterRequest):
    try:
        user = create_user(
            full_name=request.full_name,
            email=str(request.email),
            password=request.password,
        )
        return {
            "message": "Account created.",
            "user": user,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        )


@router.post("/login")
def login(request: LoginRequest):
    user = authenticate_user(
        email=str(request.email),
        password=request.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong email or password.",
        )

    return {
        "message": "Signed in.",
        "user": user,
        "token": create_session(user["user_id"]),
    }


@router.get("/me")
def me(user: dict = Depends(current_user)):
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credentials:
        with SessionLocal.begin() as db:
            db.execute(delete(user_sessions).where(
                user_sessions.c.token_hash == _hash_token(credentials.credentials)))
