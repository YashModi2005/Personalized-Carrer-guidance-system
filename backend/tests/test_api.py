import time

import jwt
import pytest
from fastapi.testclient import TestClient

import auth
import config
import database
from main import app

client = TestClient(app)
GOOD = "secret123"
ANSWERS = {"name": "Asha", "academic_percentage": 80, "interests": "statistics and data", "tech_skills": "Python, SQL",
           "soft_skills": "Critical thinking", "extracurriculars": ""}


def signup(username, password=GOOD, **extra):
    return client.post("/auth/signup", json={"username": username, "password": password, **extra})


def login(username, password=GOOD, **extra):
    return client.post("/auth/login", data={"username": username, "password": password, **extra})


def headers(username, **extra):
    return {"Authorization": f"Bearer {login(username, **extra).json()['access_token']}"}


@pytest.fixture(scope="module", autouse=True)
def accounts():
    for name in ("asha", "ravi"):
        assert signup(name).status_code == 200
    assert signup("boss", role="counselor", secret_key=config.ADMIN_SECRET_KEY).status_code == 200


@pytest.mark.parametrize("password", ["1", "short1", "onlyletters", "1234567890", "a1" * 100])
def test_weak_passwords_are_refused_with_a_readable_message(password):
    reply = signup("weak_user", password)
    assert reply.status_code == 400 and isinstance(reply.json()["detail"], str)


def test_duplicate_and_wrong_logins():
    assert signup("ASHA").status_code == 400
    assert login("asha", "wrong1234").status_code == 401
    assert login("nobody").status_code == 401


@pytest.mark.parametrize("key", ["admin", "", None, "wrong"])
def test_admin_needs_the_real_key(key):
    assert signup("fake_boss", role="counselor", secret_key=key).status_code == 403
    assert login("boss", secret_key=key or "").status_code == 403


def test_unknown_role_is_refused():
    assert signup("odd", role="superuser").status_code == 422


def test_tokens_signed_with_the_old_public_key_are_refused():
    forged = jwt.encode({"sub": "boss", "exp": time.time() + 600}, "CareerPilotAuroraCosmicVibranceSecretKey", algorithm="HS256")
    assert client.get("/admin/stats", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


def test_expired_tokens_are_refused():
    old = jwt.encode({"sub": "asha", "exp": time.time() - 5}, config.JWT_SECRET, algorithm="HS256")
    assert client.get("/student/history", headers={"Authorization": f"Bearer {old}"}).status_code == 401


def test_pages_need_the_right_login():
    for method, path in (("get", "/admin/stats"), ("get", "/admin/recommendations"), ("get", "/student/history"),
                         ("get", "/student/chats"), ("post", "/recommend"), ("post", "/chat")):
        assert getattr(client, method)(path).status_code == 401, path
    for path in ("/admin/stats", "/admin/recommendations"):
        assert client.get(path, headers=headers("asha")).status_code == 403


def test_full_student_and_admin_flow():
    asha, ravi = headers("asha"), headers("ravi")
    result = client.post("/recommend", json=ANSWERS, headers=asha).json()
    assert result["career_details"][0]["career_title"] == "Data Scientist"
    assert "Python" in result["career_details"][0]["why_it_matches"]

    history = client.get("/student/history", headers=asha).json()["recommendations"]
    assert len(history) == 1 and history[0]["match_level"] in ("Strong", "Good", "Possible")
    assert client.get("/student/history", headers=ravi).json()["recommendations"] == []

    chat = client.post("/chat", json={"message": "What is the salary?", "session_id": "a"}, headers=asha)
    assert "Data Scientist" in chat.json()["response"]
    assert len(client.get("/student/chats", headers=asha).json()["chats"]) == 1
    assert client.get("/student/chats", headers=ravi).json()["chats"] == []

    boss = headers("boss", secret_key=config.ADMIN_SECRET_KEY)
    stats = client.get("/admin/stats", headers=boss).json()
    assert stats["total_sessions"] == 1 and sum(stats["match_levels"].values()) == 1
    assert client.get("/admin/recommendations", headers=boss).json()["recommendations"][0]["assessment_count"] == 1


def test_junk_answers_are_not_saved():
    ravi = headers("ravi")
    reply = client.post("/recommend", json={**ANSWERS, "interests": "asdf qwer", "tech_skills": "zxcv", "soft_skills": "zz"}, headers=ravi)
    assert reply.json()["is_valid"] is False
    assert client.get("/student/history", headers=ravi).json()["recommendations"] == []


def test_a_failed_save_is_reported_without_details(monkeypatch):
    def broken(*args, **kwargs):
        raise RuntimeError("disk full at C:/private/path")
    monkeypatch.setattr(database, "save_recommendation", broken)
    reply = client.post("/recommend", json=ANSWERS, headers={**headers("asha"), "Origin": "http://localhost:5173"})
    assert reply.status_code == 500 and "private" not in reply.text
    assert reply.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_other_websites_are_not_allowed():
    assert "access-control-allow-origin" not in client.get("/", headers={"Origin": "https://evil.example"}).headers


def test_password_is_stored_hashed():
    assert auth.verify_password(GOOD, database.get_user_by_username("asha")["hashed_password"])
    assert GOOD not in database.get_user_by_username("asha")["hashed_password"]
