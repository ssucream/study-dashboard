"""대시보드 로그인(앱 비밀번호)과 LMS 연결 분리 테스트."""

import pytest
from backend.api import auth_dep
from backend.api.routes import auth as auth_route
from backend.api.state import app_state
from backend.main import app
from fastapi.testclient import TestClient

from src import db

_PUBLIC = {"/api/health", "/api/version", "/api/auth/status", "/api/auth/setup", "/api/auth/login", "/api/auth/logout"}


class _FakeScraper:
    session_alive = True


@pytest.fixture
def client(monkeypatch):
    db.init()
    monkeypatch.setattr(auth_route, "_FAILED_LOGIN_DELAY_SECONDS", 0)
    auth_dep._sessions.clear()
    app_state.scraper = None
    app_state.user_id = ""
    yield TestClient(app)
    auth_dep._sessions.clear()
    app_state.scraper = None
    app_state.user_id = ""


def _setup(client, password="Correct-horse1"):
    return client.post("/api/auth/setup", json={"password": password})


def test_every_api_route_requires_login(client):
    """LMS가 연결돼 있어도 대시보드에 로그인하지 않은 브라우저는 어떤 API도 쓸 수 없다."""
    app_state.scraper = _FakeScraper()
    checked = 0
    for path, operations in app.openapi()["paths"].items():
        if path in _PUBLIC:
            continue
        for method in operations:
            res = client.request(method, path)
            assert res.status_code == 401, f"{method} {path} → {res.status_code}"
            checked += 1
    assert checked > 30


def test_first_visit_sets_password_once(client):
    assert client.get("/api/auth/status").json() == {"authenticated": False, "setup_required": True}
    assert _setup(client).status_code == 200
    assert client.get("/api/auth/status").json() == {"authenticated": True, "setup_required": False}
    assert "Correct-horse1" not in db.get("APP_PASSWORD_HASH")
    # 이미 설정된 비밀번호는 로그인 없이 덮어쓸 수 없다
    assert _setup(TestClient(app), "Attacker-password1").status_code == 409


@pytest.mark.parametrize(
    ("password", "unmet"),
    [
        ("Ab1!xyz", "8자 이상"),
        ("abcdef1!", "영문 대문자"),
        ("ABCDEF1!", "영문 소문자"),
        ("Abcdefg!", "숫자"),
        ("Abcdefg1", "특수문자"),
        ("Abcdef1 한", "특수문자"),
    ],
)
def test_weak_password_is_rejected(client, password, unmet):
    res = _setup(client, password)
    assert res.status_code == 400
    assert res.json()["detail"] == f"비밀번호 조건이 부족합니다: {unmet}"
    assert client.get("/api/auth/status").json()["setup_required"] is True


@pytest.mark.parametrize("special", "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")
def test_every_ascii_special_character_is_accepted(client, special):
    assert _setup(client, f"Abcdef1{special}").status_code == 200


def test_login_is_per_browser(client):
    _setup(client)
    other = TestClient(app)
    assert other.get("/api/lms/status").status_code == 401
    assert other.post("/api/auth/login", json={"password": "wrong-password"}).status_code == 401
    assert other.get("/api/lms/status").status_code == 401
    assert other.post("/api/auth/login", json={"password": "Correct-horse1"}).status_code == 200
    assert other.get("/api/lms/status").status_code == 200


def test_session_expires(client, monkeypatch):
    _setup(client)
    now = auth_dep.time.time()
    monkeypatch.setattr(auth_dep.time, "time", lambda: now + auth_dep._SESSION_TTL_SECONDS + 1)
    assert client.get("/api/lms/status").status_code == 401


def test_session_cookie_is_protected(client):
    cookie = client.post(
        "/api/auth/setup", json={"password": "Correct-horse1"}, headers={"x-forwarded-proto": "https"}
    ).headers["set-cookie"]
    assert all(flag in cookie for flag in ("HttpOnly", "SameSite=strict", "Secure"))


def test_logout_keeps_lms_connection(client):
    _setup(client)
    token = client.cookies[auth_dep.SESSION_COOKIE]
    scraper = app_state.scraper = _FakeScraper()
    app_state.user_id = "20260001"
    client.post("/api/auth/logout")
    assert not auth_dep.is_valid_session(token)
    assert app_state.scraper is scraper


def test_lms_status_and_lms_only_routes(client):
    """LMS 미연결이면 LMS가 필요한 라우트만 409이고(401이면 프런트가 로그아웃됨) 나머지는 동작한다."""
    _setup(client)
    assert client.get("/api/lms/status").json() == {"connected": False, "user_id": ""}
    assert client.get("/api/courses/stats").status_code == 409
    assert client.get("/api/settings").status_code == 200

    app_state.scraper = _FakeScraper()
    app_state.user_id = "20260001"
    assert client.get("/api/lms/status").json() == {"connected": True, "user_id": "20260001"}
    app_state.scraper.session_alive = False  # 세션 만료
    assert client.get("/api/lms/status").json()["connected"] is False
