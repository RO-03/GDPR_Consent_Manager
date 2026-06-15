from datetime import datetime, timedelta, timezone
from typing import Annotated

import structlog
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

# --- Configuration ---
# Use a real secret key in production!
SECRET_KEY = "a-very-secret-key-that-you-should-change"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

log = structlog.get_logger(__name__)

# --- Hashing ---
# Set up the password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain-text password against a hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Creates a hash from a plain-text password."""
    return pwd_context.hash(password)


# --- Fake User Database (DD-25 / DD-26) ---
# This is our in-memory "database" of users.
# We hash the passwords on startup.
fake_users_db = {
    "admin": {
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "Admin User",
        "role": "Administrator",
        "hashed_password": get_password_hash("adminpass123"),
    },
    "compliance": {
        "username": "compliance",
        "email": "compliance@example.com",
        "full_name": "Compliance Officer",
        "role": "Compliance Officer",
        "hashed_password": get_password_hash("compliancepass123"),
    },
}


def get_user(username: str) -> dict | None:
    """Looks up a user in the fake database."""
    log.info("Security: Looking up user", username=username)
    return fake_users_db.get(username)


def authenticate_user(username: str, password: str) -> dict | None:
    """
    Authenticates a user. If successful, returns the user object.
    If not, returns None.
    """
    user = get_user(username)
    if not user:
        log.warn(
            "Security: Authentication failed",
            reason="User not found",
            username=username,
        )
        return None

    if not verify_password(password, user["hashed_password"]):
        log.warn(
            "Security: Authentication failed",
            reason="Invalid password",
            username=username,
        )
        return None

    return user


# --- JWT Token ---


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Creates a new JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


# --- Pydantic Models ---


class Token(BaseModel):
    """Pydantic model for the token response."""

    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Pydantic model for data inside the token."""

    username: str | None = None
    role: str | None = None


# --- FastAPI Dependencies (DD-26) ---

# This dependency tells FastAPI where to find the token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> TokenData:
    """
    Dependency to get the current user from a token.
    This is the core of your security.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        role: str | None = payload.get("role")
        if username is None or role is None:
            log.warn("Security: Invalid token payload", payload=payload)
            raise credentials_exception

        # Check if user exists (in case it was deleted after token was issued)
        user = get_user(username)
        if user is None:
            log.warn("Security: Token valid but user not found", username=username)
            raise credentials_exception

        return TokenData(username=username, role=role)

    except JWTError as e:
        log.warn("Security: JWT Error", error=str(e))
        raise credentials_exception


async def get_current_admin_user(
    current_user: Annotated[TokenData, Depends(get_current_user)],
) -> TokenData:
    """Dependency that ensures the user is an Administrator."""
    if current_user.role != "Administrator":
        log.warn(
            "Security: Admin access denied",
            username=current_user.username,
            role=current_user.role,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation not permitted. Requires role: Administrator",
        )
    return current_user


async def get_current_compliance_user(
    current_user: Annotated[TokenData, Depends(get_current_user)],
) -> TokenData:
    """Dependency that ensures the user is a Compliance Officer."""
    if current_user.role != "Compliance Officer":
        log.warn(
            "Security: Compliance access denied",
            username=current_user.username,
            role=current_user.role,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Operation not permitted. Requires role: Compliance Officer",
        )
    return current_user
