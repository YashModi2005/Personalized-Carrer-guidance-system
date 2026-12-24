"""Sign-up, login, consent, passwords and account deletion."""
import logging
import secrets
from typing import Literal, Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

import auth
import config
import database
import limiter
import privacy

router = APIRouter()
logger = logging.getLogger("career-pilot-api")
admin_only = auth.role_required(["counselor"])


class UserCreate(BaseModel):
    username: str
    password: str
    role: Literal["student", "counselor"] = "student"
    secret_key: Optional[str] = None


class NoticeAnswer(BaseModel):
    version: str
    age_group: Literal["adult", "minor"]


class PasswordChange(BaseModel):
    current_password: str = Field(max_length=128)
    new_password: str


class PasswordCheck(BaseModel):
    password: str = Field(max_length=128)


class ParentConsent(BaseModel):
    given: bool


class UsernameCheck(BaseModel):
    username: str


def address(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def is_admin_key(key: Optional[str]) -> bool:
    return secrets.compare_digest((key or "").encode(), config.ADMIN_SECRET_KEY.encode())


def check_password(user: dict, password: str, request: Request):
    attempt = limiter.Attempt(user["username"], address(request))
    if not auth.verify_password(password, user["hashed_password"]):
        raise HTTPException(status_code=400, detail="The current password is not correct")
    attempt.succeeded()


# ---------------------------------------------------------------- sign-up and login
@router.post("/auth/signup")
def signup(user_data: UserCreate, request: Request):
    if user_data.role == "counselor":
        attempt = limiter.Attempt("(admin key)", address(request))
        if not is_admin_key(user_data.secret_key):
            raise HTTPException(status_code=403, detail="Invalid admin secret key")
        attempt.succeeded()

    username = user_data.username.strip()
    if not 3 <= len(username) <= 50:
        raise HTTPException(status_code=400, detail="Username must be 3 to 50 characters long")
    problem = auth.password_problem(user_data.password)
    if problem:
        raise HTTPException(status_code=400, detail=problem)

    if not database.create_user(username, auth.get_password_hash(user_data.password), user_data.role):
        raise HTTPException(status_code=400, detail="Username already registered")
    return {"message": "User created successfully"}


@router.post("/auth/login")
def login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), secret_key: Optional[str] = Form(None)):
    attempt = limiter.Attempt(form_data.username, address(request))
    user = database.get_user_by_username(form_data.username.strip())
    if not user or len(form_data.password) > 128 or not auth.verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    if user["role"] == "counselor" and not is_admin_key(secret_key):
        raise HTTPException(status_code=403, detail="This is an admin account. Choose Admin and enter the admin secret key.")
    attempt.succeeded()
    return {"access_token": auth.create_access_token(user), "token_type": "bearer", "role": user["role"]}


# ---------------------------------------------------------------- the user's own account
@router.get("/privacy")
def get_privacy_notice():
    return privacy.notice()


@router.get("/account")
def get_account(user: dict = Depends(auth.get_current_user)):
    return {"username": user["username"], "role": user["role"], "status": auth.account_status(user)}


@router.post("/account/notice")
def accept_notice(answer: NoticeAnswer, user: dict = Depends(auth.get_current_user)):
    if answer.version != privacy.NOTICE_VERSION:
        raise HTTPException(status_code=409, detail="The privacy notice has changed. Please reload the page and read it again.")
    if user["age_group"] == "minor" and answer.age_group == "adult":
        raise HTTPException(status_code=409, detail="You said you are under 18. If that is wrong, ask an admin to delete this account and create a new one.")
    if user["notice_version"] != privacy.NOTICE_VERSION:
        database.accept_notice(user["id"], answer.version, answer.age_group)
    return get_account(database.get_user(user["id"]))


@router.post("/account/password")
def change_password(change: PasswordChange, request: Request, user: dict = Depends(auth.get_current_user)):
    check_password(user, change.current_password, request)
    problem = auth.password_problem(change.new_password)
    if not problem and change.new_password == change.current_password:
        problem = "Choose a password that is different from the current one"
    if problem:
        raise HTTPException(status_code=400, detail=problem)
    database.set_password(user["username"], auth.get_password_hash(change.new_password))
    return {"access_token": auth.create_access_token(database.get_user(user["id"]))}  # older logins stop working


@router.post("/account/delete")
def delete_own_account(check: PasswordCheck, request: Request, user: dict = Depends(auth.get_current_user)):
    if user["role"] != "student":
        raise HTTPException(status_code=403, detail="Admin accounts are removed on the server with manage.py")
    check_password(user, check.password, request)
    database.delete_user(user["id"])
    logger.info("Student %s deleted their account", user["id"])
    return {"message": "Your account and all its data were deleted"}


# ---------------------------------------------------------------- admins looking after students
def find_student(student_id: int) -> dict:
    student = database.get_user(student_id) if 0 < student_id < 2**31 else None
    if not student or student["role"] != "student":
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.get("/admin/students")
def get_students(admin: dict = Depends(admin_only)):
    shown = ("id", "username", "name", "created_at", "age_group", "parent_consent_at", "parent_consent_by", "assessments")
    return {"students": [{**{k: s[k] for k in shown}, "status": auth.account_status(s)} for s in database.get_students()]}


@router.post("/admin/students/{student_id}/parent-consent")
def record_parent_consent(student_id: int, consent: ParentConsent, admin: dict = Depends(admin_only)):
    student = find_student(student_id)
    if student["age_group"] != "minor":
        raise HTTPException(status_code=409, detail="This student has not said that they are under 18, so there is nothing to record")
    if consent.given and student["notice_version"] != privacy.NOTICE_VERSION:
        raise HTTPException(status_code=409, detail="The student has to read the current privacy notice first")
    database.set_parent_consent(student_id, admin["username"] if consent.given else None)
    logger.info("Admin %s set parent consent of student %s to %s", admin["id"], student_id, consent.given)
    return {"status": auth.account_status(find_student(student_id))}


@router.post("/admin/students/{student_id}/reset-password")
def reset_password(student_id: int, admin: dict = Depends(admin_only)):
    student = find_student(student_id)
    password = auth.temporary_password()
    database.set_password(student["username"], auth.get_password_hash(password), must_change=True)
    limiter.forgive(student["username"])
    logger.info("Admin %s reset the password of student %s", admin["id"], student_id)
    return {"username": student["username"], "temporary_password": password}


@router.post("/admin/students/{student_id}/delete")
def delete_student(student_id: int, check: UsernameCheck, admin: dict = Depends(admin_only)):
    student = find_student(student_id)
    if check.username.strip() != student["username"]:
        raise HTTPException(status_code=400, detail="The username does not match, so nothing was deleted")
    database.delete_user(student_id)
    logger.info("Admin %s deleted student %s", admin["id"], student_id)
    return {"message": "The account and all its data were deleted"}
