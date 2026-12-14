"""라우트 공용 접근 제어.

대시보드 로그인(앱 비밀번호)과 LMS 연결은 서로 독립이다. 대시보드 세션은 브라우저별 쿠키로
구분하고 시간이 지나면 만료되며, 만료·로그아웃돼도 LMS 연결과 자동 모드는 계속 유지된다.
"""

import secrets
import time

from backend.api.state import app_state
from fastapi import HTTPException, Request

SESSION_COOKIE = "dashboard_session"
_SESSION_TTL_SECONDS = 12 * 60 * 60

# 토큰 → 만료 시각. 메모리 전용이라 백엔드를 재시작하면 모두 다시 로그인해야 한다.
_sessions: dict[str, float] = {}


def create_session() -> str:
    now = time.time()
    for token in [t for t, expires_at in _sessions.items() if expires_at <= now]:
        del _sessions[token]
    token = secrets.token_urlsafe(32)
    _sessions[token] = now + _SESSION_TTL_SECONDS
    return token


def is_valid_session(token: str | None) -> bool:
    return _sessions.get(token or "", 0) > time.time()


def end_session(token: str | None) -> None:
    _sessions.pop(token or "", None)


def require_login(request: Request) -> None:
    """대시보드 로그인 필수. main.py가 auth를 제외한 모든 라우터에 건다."""
    if not is_valid_session(request.cookies.get(SESSION_COOKIE)):
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")


def require_lms() -> None:
    """LMS 연결 필수. 401은 프런트가 대시보드 로그인 만료로 처리하므로 409를 쓴다."""
    if not app_state.scraper or not app_state.user_id:
        raise HTTPException(status_code=409, detail="LMS에 연결되어 있지 않습니다. 설정에서 LMS 계정을 연결하세요.")
