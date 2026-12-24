import logging
import secrets
from typing import Literal, Optional

import uvicorn
from fastapi import Depends, FastAPI, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

import auth
import config
import database
from agent import coach_agent
from matcher import get_career_guidance
from schemas import ChatMessage, ChatResponse, GuidanceResponse, UserAssessment

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("career-pilot-api")

app = FastAPI(title="Personalized Career Guidance System")


@app.middleware("http")
async def report_errors(request, call_next):
    """Log the real error on the server and send the website a plain message."""
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Error in %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Something went wrong on the server. Please try again."})


# Added last so that error responses also carry the CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

# Stops the server with the real error if the database cannot be reached.
database.init_db()


class UserCreate(BaseModel):
    username: str
    password: str
    role: Literal["student", "counselor"] = "student"
    secret_key: Optional[str] = None


def is_admin_key(key: Optional[str]) -> bool:
    return secrets.compare_digest((key or "").encode(), config.ADMIN_SECRET_KEY.encode())


# Plain `def` endpoints: FastAPI runs them in worker threads, so database calls do not block others.
@app.get("/")
def root():
    return {"status": "online", "message": "Career guidance API is running"}


@app.post("/auth/signup")
def signup(user_data: UserCreate):
    if user_data.role == "counselor" and not is_admin_key(user_data.secret_key):
        raise HTTPException(status_code=403, detail="Invalid admin secret key")

    username = user_data.username.strip()
    if not 3 <= len(username) <= 50:
        raise HTTPException(status_code=400, detail="Username must be 3 to 50 characters long")
    problem = auth.password_problem(user_data.password)
    if problem:
        raise HTTPException(status_code=400, detail=problem)

    if not database.create_user(username, auth.get_password_hash(user_data.password), user_data.role):
        raise HTTPException(status_code=400, detail="Username already registered")
    return {"message": "User created successfully"}


@app.post("/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), secret_key: Optional[str] = Form(None)):
    user = database.get_user_by_username(form_data.username.strip())
    if not user or not auth.verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    if user["role"] == "counselor" and not is_admin_key(secret_key):
        raise HTTPException(status_code=403, detail="This is an admin account. Choose Admin and enter the admin secret key.")

    access_token = auth.create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer", "role": user["role"]}


@app.get("/admin/recommendations")
def get_recommendations(current_user: dict = Depends(auth.role_required(["counselor"]))):
    return {"recommendations": database.get_all_recommendations()}


@app.get("/admin/stats")
def get_admin_stats(current_user: dict = Depends(auth.role_required(["counselor"]))):
    return database.get_stats()


@app.post("/recommend", response_model=GuidanceResponse)
def recommend(assessment: UserAssessment, current_user: dict = Depends(auth.get_current_user)):
    guidance = get_career_guidance(assessment)
    if guidance.is_valid:
        top = guidance.career_details[0]
        database.save_recommendation(
            assessment, top.career_title, top.match_score, top.match_level,
            current_user["id"], guidance.model_dump_json(),
        )
    return guidance


@app.post("/chat", response_model=ChatResponse)
def chat(message: ChatMessage, current_user: dict = Depends(auth.get_current_user)):
    response = coach_agent.process_message(message, user_id=current_user["id"])
    database.save_chat(current_user["id"], message.message, response.response, session_id=message.session_id)
    return response


@app.get("/student/history")
def get_student_history(current_user: dict = Depends(auth.get_current_user)):
    return {"recommendations": database.get_user_recommendations(current_user["id"])}


@app.get("/student/chats")
def get_student_chats(current_user: dict = Depends(auth.get_current_user)):
    return {"chats": database.get_user_chats(current_user["id"], limit=100)}


if __name__ == "__main__":
    uvicorn.run("main:app", host=config.HOST, port=config.PORT, reload=True)
