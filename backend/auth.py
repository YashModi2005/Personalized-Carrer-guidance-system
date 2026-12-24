import re
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

import config
import database
import privacy

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 24 hours

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], pbkdf2_sha256__default_rounds=600_000)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def password_problem(password: str) -> Optional[str]:
    """Why a new password is not acceptable, or None if it is fine."""
    if len(password) < 8:
        return "Password must be at least 8 characters long"
    if len(password) > 128:
        return "Password must be at most 128 characters long"
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must contain at least one letter and one number"
    return None

def temporary_password() -> str:
    return f"{secrets.token_hex(4)}-a1"

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(user: dict) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    claims = {"sub": user["username"], "uid": user["id"], "version": user["token_version"], "exp": expire}
    return jwt.encode(claims, config.JWT_SECRET, algorithm=ALGORITHM)

def account_status(user: dict) -> str:
    """What the user has to do before using the app: password, notice, parent, or ok."""
    if user["must_change_password"]:
        return "password"
    if user["role"] != "student":
        return "ok"
    if user["notice_version"] != privacy.NOTICE_VERSION:
        return "notice"
    if user["age_group"] != "adult" and not user["parent_consent_at"]:
        return "parent"
    return "ok"

BLOCKED = {
    "password": "Please choose a new password first",
    "notice": "Please read the privacy notice first",
    "parent": "A parent or guardian has to agree before you can use this",
}

def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, config.JWT_SECRET, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise credentials_exception

    # The version changes with the password, so a reset also ends every older login.
    user = database.get_user(payload["uid"]) if "uid" in payload else None
    if user is None or payload.get("version") != user["token_version"]:
        raise credentials_exception
    return user

def get_ready_user(user: dict = Depends(get_current_user)):
    """A user with their own password and every consent in place."""
    status_now = account_status(user)
    if status_now != "ok":
        raise HTTPException(status_code=403, detail=BLOCKED[status_now])
    return user

def role_required(allowed_roles: list):
    def role_checker(current_user: dict = Depends(get_ready_user)):
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource"
            )
        return current_user
    return role_checker
