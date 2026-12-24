import sqlite3
import time

import jwt
import pytest
from fastapi.testclient import TestClient

import auth
import config
import database
import database_sqlite
import privacy
from assessment import QUIZ
from main import app
from students import TUNING, student

client = TestClient(app)
GOOD = "secret123"
ANSWERS = {**TUNING["class 10, loves computers and maths"][0].model_dump(), "name": "Asha"}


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
        reply = client.post("/account/notice", json={"version": privacy.NOTICE_VERSION, "age_group": "adult"}, headers=headers(name))
        assert reply.json()["status"] == "ok"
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
    top = result["matches"][0]["title"]
    assert result["id"] and top == "AI Engineer"

    history = client.get("/student/history", headers=asha).json()["recommendations"]
    assert len(history) == 1 and history[0]["match_level"] in ("Strong", "Good", "Possible")
    assert client.get("/student/history", headers=ravi).json()["recommendations"] == []

    chat = client.post("/chat", json={"message": "What is the salary?", "session_id": "a"}, headers=asha)
    assert top in chat.json()["response"]
    assert len(client.get("/student/chats", headers=asha).json()["chats"]) == 1
    assert client.get("/student/chats", headers=ravi).json()["chats"] == []

    boss = headers("boss", secret_key=config.ADMIN_SECRET_KEY)
    stats = client.get("/admin/stats", headers=boss).json()
    assert stats["total_sessions"] == 1 and sum(stats["match_levels"].values()) == 1
    assert client.get("/admin/recommendations", headers=boss).json()["recommendations"][0]["assessment_count"] == 1


def test_not_for_me_replaces_the_saved_result():
    asha, ravi = headers("asha"), headers("ravi")
    before = len(client.get("/student/history", headers=asha).json()["recommendations"])
    first = client.post("/recommend", json=ANSWERS, headers=asha).json()
    hidden = first["matches"][0]["title"]
    url, body = f"/recommend?assessment_id={first['id']}", {**ANSWERS, "exclude": [hidden]}
    assert client.post(url, json=body, headers=ravi).status_code == 404  # not Ravi's result
    second = client.post(url, json=body, headers=asha).json()
    assert second["id"] == first["id"] and second["matches"][0]["title"] != hidden
    saved = client.get("/student/history", headers=asha).json()["recommendations"]
    assert len(saved) == before + 1 and saved[0]["predicted_career"] == second["matches"][0]["title"]
    # without the profile on screen, the coach uses the saved one
    reply = client.post("/chat", json={"message": "What's my top match?", "session_id": "z"}, headers=asha).json()
    assert second["matches"][0]["title"] in reply["response"]


def test_questions_match_what_the_api_accepts():
    q = client.get("/questions").json()
    assert [i["id"] for i in q["quiz"]] == [i[0] for i in QUIZ] and set(q["strengths"]) == set(ANSWERS["strengths"])


def test_incomplete_answers_get_a_readable_error():
    reply = client.post("/recommend", json={**ANSWERS, "stage": "senior"}, headers=headers("asha"))
    assert reply.status_code == 422 and "Class 11-12 subjects" in reply.json()["detail"][0]["msg"]


def test_a_database_from_the_previous_version_still_works(tmp_path, monkeypatch):
    path = str(tmp_path / "old.sqlite3")
    with sqlite3.connect(path) as old:
        old.executescript(database_sqlite.SCHEMA.replace("    profile_json TEXT,\n", ""))
        old.execute("INSERT INTO users (username, hashed_password, role) VALUES ('old', 'x', 'student')")
        old.execute("INSERT INTO recommendations (user_id, name, predicted_career, full_json) VALUES (1, 'Old', 'Doctor', '{}')")
    old.close()
    monkeypatch.setattr(config, "SQLITE_PATH", path)
    database_sqlite.init_db()
    database_sqlite.init_db()
    assert database_sqlite.get_latest_recommendation(1)["profile_json"] is None
    assert database_sqlite.save_recommendation(1, "New", None, "Nurse", 1, "Good", "{}", "{}") == 2


def test_answers_without_direction_are_not_saved():
    ravi = headers("ravi")
    flat = student("school", "R3 I3 A3 S3 E3 C3", "")[0].model_dump()
    assert client.post("/recommend", json=flat, headers=ravi).json()["is_valid"] is False
    assert client.get("/student/history", headers=ravi).json()["recommendations"] == []


def test_a_failed_save_is_reported_without_details(monkeypatch):
    def broken(*args, **kwargs):
        raise RuntimeError("disk full at C:/private/path")
    monkeypatch.setattr(database, "save_recommendation", broken)
    reply = client.post("/recommend", json=ANSWERS, headers={**headers("asha"), "Origin": "http://localhost:5180"})
    assert reply.status_code == 500 and "private" not in reply.text
    assert reply.headers["access-control-allow-origin"] == "http://localhost:5180"


def test_bad_input_is_refused_without_a_crash_or_an_echo():
    head = headers("asha")
    raw = {**head, "Content-Type": "application/json"}
    assert client.post("/recommend", content=b'{"marks": NaN}', headers=raw).status_code == 422
    assert client.post("/recommend?assessment_id=999999999999999999999999", json=ANSWERS, headers=head).status_code == 422
    assert client.post("/chat", content=b"x" * 200_000, headers=raw).status_code == 413
    reply = client.post("/auth/signup", json={"username": "someone", "password": ["sent-password1"]})
    assert reply.status_code == 422 and "sent-password1" not in reply.text


def test_large_replies_are_compressed():
    assert client.get("/questions").headers["content-encoding"] == "gzip"


def test_other_websites_are_not_allowed():
    assert "access-control-allow-origin" not in client.get("/health", headers={"Origin": "https://evil.example"}).headers


def test_password_is_stored_hashed():
    assert auth.verify_password(GOOD, database.get_user_by_username("asha")["hashed_password"])
    assert GOOD not in database.get_user_by_username("asha")["hashed_password"]
