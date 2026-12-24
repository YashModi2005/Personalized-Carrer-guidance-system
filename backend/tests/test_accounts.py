"""Login limit, privacy notice, parent consent, password reset, deletion, backups and production settings."""
import os
import sqlite3
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import jwt
import pytest
from fastapi.testclient import TestClient

import auth
import backup
import config
import database
import database_sqlite
import limiter
import privacy
from conftest import REAL_ROUNDS
from main import app
from students import TUNING

client = TestClient(app)
GOOD, KEY = "secret123", config.ADMIN_SECRET_KEY
ANSWERS = {**TUNING["class 10, loves computers and maths"][0].model_dump(), "name": "Test"}
BACKEND = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def fresh_database(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SQLITE_PATH", str(tmp_path / "app.sqlite3"))
    monkeypatch.setattr(config, "BACKUP_DIR", str(tmp_path / "backups"))
    database.init_db()


def login(name, password=GOOD, key=None):
    return client.post("/auth/login", data={"username": name, "password": password, **({"secret_key": key} if key else {})})


def person(name, age_group=None, password=GOOD):
    """Signs up and returns the login headers."""
    assert client.post("/auth/signup", json={"username": name, "password": password}).status_code == 200
    head = {"Authorization": f"Bearer {login(name, password).json()['access_token']}"}
    if age_group:
        assert agree(head, age_group).status_code == 200
    return head


def agree(head, age_group, version=privacy.NOTICE_VERSION):
    return client.post("/account/notice", json={"version": version, "age_group": age_group}, headers=head)


def boss():
    client.post("/auth/signup", json={"username": "boss", "password": GOOD, "role": "counselor", "secret_key": KEY})
    return {"Authorization": f"Bearer {login('boss', key=KEY).json()['access_token']}"}


def status(head):
    return client.get("/account", headers=head).json().get("status")


def id_of(name):
    return database.get_user_by_username(name)["id"]


def use_app(head):
    """Every address that reads or stores a student's data."""
    return {client.post("/recommend", json=ANSWERS, headers=head).status_code,
            client.post("/chat", json={"message": "What are the fees?", "session_id": "a"}, headers=head).status_code,
            client.get("/student/history", headers=head).status_code, client.get("/student/chats", headers=head).status_code}


# ---------------------------------------------------------------- login limit
def test_guessing_a_password_is_stopped_even_with_the_right_one():
    person("asha")
    assert [login("asha", f"wrong{i}").status_code for i in range(7)] == [401] * 5 + [429] * 2
    blocked = login("ASHA ")
    assert blocked.status_code == 429 and int(blocked.headers["retry-after"]) > 0 and "Try again in 15 minutes" in blocked.json()["detail"]


def test_guesses_at_the_same_moment_are_stopped_too():
    person("asha")
    with ThreadPoolExecutor(20) as pool:
        codes = list(pool.map(lambda i: login("asha", f"wrong{i}").status_code, range(40)))
    assert codes.count(401) == 5 and codes.count(429) == 35


def test_others_at_the_same_school_can_still_log_in(monkeypatch):
    person("asha"), person("ravi")
    for i in range(6):
        login("asha", f"wrong{i}")
    assert login("ravi").status_code == 200
    now = time.monotonic()
    monkeypatch.setattr(limiter.time, "monotonic", lambda: now + limiter.WINDOW + 1)
    assert login("asha").status_code == 200


def test_a_few_typing_mistakes_are_forgotten_after_a_good_login():
    person("asha")
    for _ in range(4):
        for i in range(4):
            assert login("asha", f"wrong{i}").status_code == 401
        assert login("asha").status_code == 200


def test_changing_the_address_does_not_help_forever():
    for i in range(limiter.PER_USER):
        limiter.Attempt("asha", f"10.0.0.{i}")
    with pytest.raises(limiter.HTTPException):
        limiter.Attempt("asha", "10.9.9.9")


def test_the_admin_key_cannot_be_guessed():
    boss()
    assert [login("boss", key=f"k{i}").status_code for i in range(6)] == [403] * 5 + [429]
    codes = [client.post("/auth/signup", json={"username": f"x{i}", "password": GOOD, "role": "counselor", "secret_key": "no"}).status_code for i in range(6)]
    assert codes == [403] * 5 + [429]


def test_passwords_are_hashed_slowly_enough():
    assert REAL_ROUNDS >= 600_000


# ---------------------------------------------------------------- notice and parent consent
def test_nothing_works_before_the_notice_is_accepted():
    head = person("asha")
    assert status(head) == "notice" and use_app(head) == {403}
    assert agree(head, "adult", version="old").status_code == 409
    agree(head, "adult")
    assert status(head) == "ok" and use_app(head) == {200}


def test_a_minor_waits_for_a_parent_and_cannot_change_the_age():
    head, admin = person("asha", "minor"), boss()
    assert status(head) == "parent" and use_app(head) == {403}
    assert agree(head, "adult").status_code == 409 and status(head) == "parent"
    url = f"/admin/students/{id_of('asha')}/parent-consent"
    assert client.post(url, json={"given": True}, headers=head).status_code == 403  # not by the student
    assert client.post(url, json={"given": True}, headers=admin).json()["status"] == "ok" and use_app(head) == {200}
    row = client.get("/admin/students", headers=admin).json()["students"][0]
    assert row["parent_consent_by"] == "boss" and row["parent_consent_at"] and row["assessments"] == 1 and "hashed_password" not in row
    assert client.post(url, json={"given": False}, headers=admin).json()["status"] == "parent" and use_app(head) == {403}


def test_a_new_notice_asks_everyone_again(monkeypatch):
    head, admin = person("asha", "minor"), boss()
    url = f"/admin/students/{id_of('asha')}/parent-consent"
    client.post(url, json={"given": True}, headers=admin)
    monkeypatch.setattr(privacy, "NOTICE_VERSION", "next")
    assert status(head) == "notice" and client.post(url, json={"given": True}, headers=admin).status_code == 409
    agree(head, "minor", "next")
    assert status(head) == "parent"


def test_consent_is_not_recorded_for_an_adult():
    person("asha", "adult")
    assert client.post(f"/admin/students/{id_of('asha')}/parent-consent", json={"given": True}, headers=boss()).status_code == 409


def test_the_notice_can_be_read_without_a_login():
    text = str(client.get("/privacy").json())
    assert "under 18" in text and "coach" in text


# ---------------------------------------------------------------- passwords
def test_admin_reset_gives_a_password_for_one_use():
    head, admin = person("asha", "adult"), boss()
    for i in range(6):
        login("asha", f"wrong{i}")
    reply = client.post(f"/admin/students/{id_of('asha')}/reset-password", headers=admin).json()
    assert client.get("/account", headers=head).status_code == 401  # the old login ended
    assert login("asha").status_code == 401
    temporary = reply["temporary_password"]
    new = login("asha", temporary)  # not blocked any more
    head = {"Authorization": f"Bearer {new.json()['access_token']}"}
    assert status(head) == "password" and use_app(head) == {403}
    change = lambda current, wanted: client.post("/account/password", json={"current_password": current, "new_password": wanted}, headers=head)
    assert change(temporary, temporary).status_code == 400 and change(temporary, "short").status_code == 400 and change("wrong", "better456").status_code == 400
    done = change(temporary, "better456")
    assert status(head) is None  # that login ended as well
    head = {"Authorization": f"Bearer {done.json()['access_token']}"}
    assert status(head) == "ok" and login("asha", temporary).status_code == 401 and login("asha", "better456").status_code == 200


def test_a_stolen_login_cannot_guess_the_password():
    head = person("asha", "adult")
    codes = [client.post("/account/delete", json={"password": f"wrong{i}"}, headers=head).status_code for i in range(6)]
    assert codes == [400] * 5 + [429] and database.get_user_by_username("asha")


def test_only_admins_manage_students_and_only_students():
    head, admin = person("asha", "adult"), boss()
    for path, body in (("reset-password", None), ("delete", {"username": "boss"}), ("parent-consent", {"given": True})):
        assert client.post(f"/admin/students/{id_of('boss')}/{path}", json=body, headers=admin).status_code == 404
        assert client.post(f"/admin/students/{id_of('asha')}/{path}", json=body, headers=head).status_code == 403
        assert client.post(f"/admin/students/{id_of('asha')}/{path}", json=body).status_code == 401
    assert client.get("/admin/students", headers=head).status_code == 403


# ---------------------------------------------------------------- deletion
def rows_of(user_id):
    with database_sqlite.connect() as conn:
        return [conn.execute(f"SELECT COUNT(*) FROM {t} WHERE {c} = ?", (user_id,)).fetchone()[0]
                for t, c in (("users", "id"), ("recommendations", "user_id"), ("chats", "user_id"))]


def test_a_student_deletes_everything_but_only_their_own():
    asha, ravi = person("asha", "adult"), person("ravi", "adult")
    use_app(asha), use_app(ravi)
    client.post("/chat", json={"message": "a very private worry", "session_id": "a"}, headers=asha)
    mine, other = id_of("asha"), id_of("ravi")
    assert client.post("/account/delete", json={"password": GOOD}, headers=asha).status_code == 200
    assert rows_of(mine) == [0, 0, 0] and rows_of(other) == [1, 1, 1]
    assert b"a very private worry" not in Path(config.SQLITE_PATH).read_bytes()  # really gone from the file
    assert client.get("/account", headers=asha).status_code == 401
    again = person("asha")  # the same name is a new account, and the old login does not open it
    assert client.get("/account", headers=asha).status_code == 401 and status(again) == "notice"


def test_waiting_students_can_delete_their_account():
    head = person("asha", "minor")
    assert client.post("/account/delete", json={"password": GOOD}, headers=head).status_code == 200


def test_admin_deletes_a_student_only_with_the_right_name():
    head, admin = person("asha", "adult"), boss()
    use_app(head)
    number = id_of("asha")
    url = f"/admin/students/{number}/delete"
    assert client.post(url, json={"username": "ravi"}, headers=admin).status_code == 400 and rows_of(number)[0] == 1
    assert client.post(url, json={"username": "asha"}, headers=admin).status_code == 200 and rows_of(number) == [0, 0, 0]
    assert client.post("/account/delete", json={"password": GOOD}, headers=admin).status_code == 403


def test_logins_without_an_account_number_are_refused():
    person("asha")
    old = jwt.encode({"sub": "asha", "exp": time.time() + 600}, config.JWT_SECRET, algorithm="HS256")
    assert client.get("/account", headers={"Authorization": f"Bearer {old}"}).status_code == 401


# ---------------------------------------------------------------- backups
def test_restore_brings_data_back_but_not_deleted_students():
    asha, ravi = person("asha", "adult"), person("ravi", "adult")
    use_app(asha), use_app(ravi)
    saved, gone = backup.make_backup(), id_of("asha")
    client.post("/account/delete", json={"password": GOOD}, headers=asha)
    person("late")
    with database_sqlite.connect() as conn:
        conn.execute("DELETE FROM recommendations")  # the accident
    safety = backup.restore(saved)
    assert database.get_user_by_username("asha") is None and rows_of(gone) == [0, 0, 0]
    assert rows_of(id_of("ravi")) == [1, 1, 1] and safety.exists()
    assert client.get("/account", headers=ravi).status_code == 401 and login("ravi").status_code == 200
    person("new")
    assert id_of("new") > gone


def test_damaged_and_foreign_files_are_not_restored(tmp_path):
    person("asha")
    bad = tmp_path / "bad.sqlite3"
    bad.write_bytes(b"not a database" * 100)
    other = tmp_path / "other.sqlite3"
    with sqlite3.connect(other) as conn:
        conn.execute("CREATE TABLE things (id INTEGER)")
    conn.close()
    for file in (bad, other):
        with pytest.raises(Exception):
            backup.restore(file)
    assert database.get_user_by_username("asha")


def test_old_backups_are_removed_but_never_the_newest(monkeypatch):
    first, second = backup.make_backup(), backup.make_backup()
    long_ago = time.time() - (config.BACKUP_DAYS + 1) * backup.DAY
    os.utime(first, (long_ago, long_ago)), os.utime(second, (long_ago, long_ago))
    third = backup.make_backup()
    assert backup.backups() == [third]


def test_a_failed_backup_leaves_the_old_ones(monkeypatch):
    first = backup.make_backup()
    monkeypatch.setattr(backup, "check", lambda path: (_ for _ in ()).throw(RuntimeError("damaged")))
    with pytest.raises(RuntimeError):
        backup.make_backup()
    assert list(backup.folder().iterdir()) == [first]


def test_the_server_makes_a_backup_when_it_starts():
    person("asha")
    with TestClient(app):
        for _ in range(100):
            if backup.backups():
                break
            time.sleep(0.05)
    assert len(backup.backups()) == 1 and client.get("/admin/stats", headers=boss()).json()["last_backup"]


# ---------------------------------------------------------------- production
def run_production(tmp_path, code="import main", **settings):
    site = tmp_path / "site"
    (site / "assets").mkdir(parents=True, exist_ok=True)
    (site / "index.html").write_text("<title>CareerPilot</title>")
    (site / "assets" / "a.js").write_text("1")
    good = dict(ENV="production", JWT_SECRET="j" * 40, ADMIN_SECRET_KEY="k" * 20, DATA_DIR=str(tmp_path / "data"), WEBSITE_DIR=str(site),
                ORG_NAME="Test School", PRIVACY_CONTACT="the office", SQLITE_PATH="", BACKUP_DIR="", DB_ENGINE="sqlite")
    env = {**os.environ, **good, **settings}
    return subprocess.run([sys.executable, "-c", code], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=60)


def test_production_refuses_missing_settings(tmp_path):
    reply = run_production(tmp_path, "import config", JWT_SECRET="", ADMIN_SECRET_KEY="short", DATA_DIR="", ORG_NAME="", PRIVACY_CONTACT="")
    assert reply.returncode != 0
    for name in ("JWT_SECRET", "ADMIN_SECRET_KEY", "DATA_DIR", "ORG_NAME", "PRIVACY_CONTACT"):
        assert name in reply.stderr


def test_production_serves_the_website_and_the_api_together(tmp_path):
    code = """
from fastapi.testclient import TestClient
import main
with TestClient(main.app) as c:
    page, script, api = c.get('/'), c.get('/assets/a.js'), c.get('/privacy')
    assert 'CareerPilot' in page.text and "default-src 'self'" in page.headers['content-security-policy']
    assert 'immutable' in script.headers['cache-control'] and page.headers['cache-control'] == api.headers['cache-control'] == 'no-store'
    assert 'Test School' in api.text and c.get('/health').json() == {'status': 'online'}
    assert c.get('/docs').status_code == c.get('/openapi.json').status_code == c.get('/../config.py').status_code == 404
print('fine')
"""
    reply = run_production(tmp_path, code)
    assert "fine" in reply.stdout, reply.stderr
