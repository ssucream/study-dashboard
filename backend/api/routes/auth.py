"""대시보드 로그인 — LMS 계정과 무관한 앱 전용 비밀번호."""

import asyncio

from backend.api.auth_dep import SESSION_COOKIE, create_session, end_session, is_valid_session
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel

from src import db, event_log
from src.crypto import hash_password, verify_password

router = APIRouter()

_PASSWORD_KEY = "APP_PASSWORD_HASH"
_MIN_PASSWORD_LENGTH = 8
_FAILED_LOGIN_DELAY_SECONDS = 1.0
# 비밀번호 확인을 직렬화한다 — 실패 지연과 합쳐 무차별 대입을 초당 1회로 제한한다.
_password_lock = asyncio.Lock()


class PasswordRequest(BaseModel):
    password: str


def _start_session(request: Request, response: Response) -> None:
    response.set_cookie(
        SESSION_COOKIE,
        create_session(),
        httponly=True,
        samesite="strict",
        # nginx(HTTPS) 경유가 아닌 로컬 HTTP 직접 접속에서는 Secure 쿠키가 저장되지 않는다
        secure=request.headers.get("x-forwarded-proto") == "https",
    )


@router.post("/setup")
async def setup(req: PasswordRequest, request: Request, response: Response):
    """최초 접속 시 1회 대시보드 비밀번호를 지정한다."""
    if len(req.password) < _MIN_PASSWORD_LENGTH:
        raise HTTPException(status_code=400, detail=f"비밀번호는 {_MIN_PASSWORD_LENGTH}자 이상이어야 합니다.")
    async with _password_lock:
        if db.get(_PASSWORD_KEY):
            raise HTTPException(status_code=409, detail="비밀번호가 이미 설정되어 있습니다. 로그인하세요.")
        db.set(_PASSWORD_KEY, await asyncio.to_thread(hash_password, req.password))
    event_log.record_event(
        event_type="auth", action="password_setup", status="success", message="대시보드 비밀번호 설정"
    )
    _start_session(request, response)
    return {"success": True}


@router.post("/login")
async def login(req: PasswordRequest, request: Request, response: Response):
    async with _password_lock:
        stored = db.get(_PASSWORD_KEY)
        if not stored:
            raise HTTPException(status_code=409, detail="비밀번호를 먼저 설정하세요.")
        ok = await asyncio.to_thread(verify_password, req.password, stored)
        if not ok:
            await asyncio.sleep(_FAILED_LOGIN_DELAY_SECONDS)
    if not ok:
        event_log.record_event(
            event_type="auth",
            action="login",
            status="failed",
            error_code="invalid_password",
            error_message="비밀번호가 올바르지 않습니다.",
        )
        raise HTTPException(status_code=401, detail="비밀번호가 올바르지 않습니다.")
    event_log.record_event(event_type="auth", action="login", status="success", message="대시보드 로그인")
    _start_session(request, response)
    return {"success": True}


@router.post("/logout")
async def logout(request: Request, response: Response):
    """이 브라우저의 대시보드 세션만 끝낸다. LMS 연결과 자동 모드는 유지된다."""
    token = request.cookies.get(SESSION_COOKIE)
    if is_valid_session(token):
        end_session(token)
        event_log.record_event(event_type="auth", action="logout", status="success", message="대시보드 로그아웃")
    response.delete_cookie(SESSION_COOKIE)
    return {"success": True}


@router.get("/status")
async def status(request: Request):
    return {
        "authenticated": is_valid_session(request.cookies.get(SESSION_COOKIE)),
        "setup_required": not db.get(_PASSWORD_KEY),
    }
