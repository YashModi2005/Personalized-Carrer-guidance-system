import logging
from contextlib import asynccontextmanager
from typing import Optional

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

import accounts
import auth
import backup
import config
import database
from agent import coach_agent
from assessment import questions
from guidance import get_guidance
from schemas import ChatMessage, ChatResponse, Guidance, Profile

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("career-pilot-api")


@asynccontextmanager
async def lifespan(_):
    backup.start_daily()
    yield


# The API documentation pages are for development only.
app = FastAPI(title="Personalized Career Guidance System", lifespan=lifespan,
              **({"docs_url": None, "redoc_url": None, "openapi_url": None} if config.PRODUCTION else {}))

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
}
if config.PRODUCTION:
    SECURITY_HEADERS |= {
        "Strict-Transport-Security": "max-age=31536000",
        "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; "
                                   "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'",
    }


@app.middleware("http")
async def report_errors(request, call_next):
    """Log the real error on the server and send the website a plain message."""
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Error in %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Something went wrong on the server. Please try again."})


MAX_BODY = 100_000  # bytes; the largest real request is under 20 KB


@app.middleware("http")
async def limit_body(request, call_next):
    """Refuse huge requests before reading them."""
    length = request.headers.get("content-length", "0")
    if "transfer-encoding" in request.headers or not length.isdigit() or int(length) > MAX_BODY:
        return JSONResponse(status_code=413, content={"detail": "That request is too large."})
    return await call_next(request)


@app.exception_handler(RequestValidationError)
async def bad_input(_, error):
    """Say what is wrong without repeating what was sent: it may hold a password, or a value JSON cannot carry."""
    return JSONResponse(status_code=422, content={"detail": [{k: e[k] for k in ("type", "loc", "msg")} for e in error.errors()]})


@app.middleware("http")
async def protect_answers(request, call_next):
    """Browsers and proxies must not keep copies of student data. Built files have unique names and may be kept."""
    response = await call_next(request)
    response.headers.update(SECURITY_HEADERS)
    built = request.url.path.startswith("/assets/") and response.status_code == 200
    response.headers["Cache-Control"] = "public, max-age=31536000, immutable" if built else "no-store"
    return response


# Compressed pages reach students on slow connections about three times sooner.
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Added last so that error responses also carry the CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

# Stops the server with the real error if the database cannot be reached.
database.init_db()
app.include_router(accounts.router)


# Plain `def` endpoints: FastAPI runs them in worker threads, so database calls do not block others.
@app.get("/health")
def health():
    database.get_user(0)  # fails if the database cannot be reached
    return {"status": "online"}


@app.get("/admin/recommendations")
def get_recommendations(current_user: dict = Depends(auth.role_required(["counselor"]))):
    return {"recommendations": database.get_all_recommendations()}


@app.get("/admin/stats")
def get_admin_stats(current_user: dict = Depends(auth.role_required(["counselor"]))):
    return {**database.get_stats(), "last_backup": backup.last_backup(), "backups_on": bool(config.BACKUP_DIR) and config.DB_ENGINE == "sqlite"}


@app.get("/questions")
def get_questions():
    return questions()


@app.post("/recommend", response_model=Guidance)
def recommend(profile: Profile, assessment_id: Optional[int] = Query(default=None, ge=1, le=2_147_483_647), current_user: dict = Depends(auth.get_ready_user)):
    """With assessment_id, the result replaces that saved one, for example after "Not for me"."""
    guidance = get_guidance(profile)
    if guidance.is_valid:
        top = guidance.matches[0]
        result = (top.title, top.score, top.level, guidance.model_dump_json(), profile.model_dump_json())
        if assessment_id is None:
            guidance.id = database.save_recommendation(current_user["id"], profile.name, profile.marks, *result)
        elif database.update_recommendation(assessment_id, current_user["id"], *result):
            guidance.id = assessment_id
        else:
            raise HTTPException(status_code=404, detail="This result was not found in your history")
    return guidance


@app.post("/chat", response_model=ChatResponse)
def chat(message: ChatMessage, current_user: dict = Depends(auth.get_ready_user)):
    response = coach_agent.process_message(message, user_id=current_user["id"])
    database.save_chat(current_user["id"], message.message, response.response, session_id=message.session_id)
    return response


@app.get("/student/history")
def get_student_history(current_user: dict = Depends(auth.get_ready_user)):
    return {"recommendations": database.get_user_recommendations(current_user["id"])}


@app.get("/student/chats")
def get_student_chats(current_user: dict = Depends(auth.get_ready_user)):
    return {"chats": database.get_user_chats(current_user["id"], limit=100)}


if config.PRODUCTION:
    # Last, so that every API address above wins over a file with the same name.
    app.mount("/", StaticFiles(directory=config.WEBSITE_DIR, html=True), name="website")


if __name__ == "__main__":
    uvicorn.run("main:app", host=config.HOST, port=config.PORT, reload=not config.PRODUCTION)
