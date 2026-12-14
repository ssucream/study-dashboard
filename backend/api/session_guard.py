"""LMS 세션이 실행 도중 만료되는 경우를 감지해 연결 상태에 반영하고 알린다.

여기서 다루는 것은 LMS 연결뿐이며 대시보드 로그인(auth_dep)은 건드리지 않는다.

백엔드 재시작 후 `_resume_auto_from_saved_session()`(backend/main.py)이 저장된 세션
쿠키만으로 `CourseScraper(username="", password="")`를 복원하는 경우가 있다. 그 시점엔
쿠키가 유효해 정상 동작하지만, 시간이 지나 LMS 세션이 만료되면 자동 재로그인에 필요한
학번/비밀번호가 메모리에 없어 매 요청마다 같은 RuntimeError가 반복된다. 이 상태는
스스로 회복할 수 없으므로, 조용히 반복 실패시키는 대신 명확하게 LMS 연결 해제 상태로
전환해 사용자가 설정에서 다시 연결하도록 안내한다.
"""

import asyncio
import logging
from contextlib import suppress

from backend.api.state import app_state

logger = logging.getLogger(__name__)

_UNRECOVERABLE_MARKER = "재로그인 실패"


def is_unrecoverable_session_loss(scraper, exc: Exception) -> bool:
    """자격증명 없는(쿠키 전용) 세션이 만료되어 자동 재로그인도 실패한 경우인지 판별한다.

    학번/비밀번호가 있는 세션의 재로그인 실패는 여기 해당하지 않는다 — SSO 장애 등
    일시적 원인일 수 있어, 기존처럼 에러만 남기고 다음 시도에서 회복할 기회를 준다.
    """
    if scraper is None or not isinstance(exc, RuntimeError):
        return False
    if getattr(scraper, "username", "") or getattr(scraper, "password", ""):
        return False
    return _UNRECOVERABLE_MARKER in str(exc)


async def force_logout_on_session_loss(scraper) -> None:
    """LMS 연결을 정리하고 해제 상태로 전환한 뒤 텔레그램으로 알린다.

    자동 모드 지속 상태(DB의 AUTO_ENABLED)는 건드리지 않는다 — 수동 연결 해제와 동일하게,
    다음 연결 시 `resume_persisted_auto()`가 자동 모드를 재개할 수 있어야 한다.
    """
    user_id = app_state.user_id

    with suppress(Exception):
        await scraper.close()
    app_state.scraper = None
    app_state.user_id = ""
    app_state.courses = []
    app_state.details = []

    await _report_session_loss(user_id)


async def _report_session_loss(user_id: str) -> None:
    """LMS 세션 만료를 행위 로그와 텔레그램으로 알린다."""
    from src import event_log
    from src.config import Config

    masked_user = event_log.mask_user_id(user_id)
    logger.warning("LMS 세션 만료 — 다시 연결이 필요합니다 (user=%s)", masked_user)
    with suppress(Exception):
        event_log.record_event(
            event_type="auth",
            action="session_expired",
            status="failed",
            actor_user_id=masked_user,
            message="LMS 세션이 만료되어 다시 연결이 필요합니다.",
        )

    if Config.should_notify("error"):
        from src.notifier import telegram_notifier

        loop = asyncio.get_running_loop()
        with suppress(Exception):
            await loop.run_in_executor(
                None,
                telegram_notifier.notify_session_expired_mid_run,
                Config.TELEGRAM_BOT_TOKEN,
                Config.TELEGRAM_CHAT_ID,
            )


# 세션 상태 주기 점검. 이게 없으면 아무도 LMS에 접근하지 않는 동안(자동 모드 꺼짐·사용자 미접속)
# 세션이 만료돼도 다음 웹 접속 때에야 감지되어 텔레그램 알림이 늦게 온다.
# 부수 효과로 주기적 접속이 LMS 세션을 살려두는 keepalive 역할도 한다.
# 간격·ON/OFF는 설정(SESSION_CHECK_*)에서 읽고, 설정 변경이 1분 안에 반영되도록 1분마다 깨어난다.
_WATCHDOG_TICK_SECONDS = 60


async def _refresh_course_cache(scraper) -> None:
    """대시보드 과목·강의 목록을 LMS 최신 상태로 갱신한다 (세션 점검 주기마다).

    이게 없으면 목록은 자동 모드 스케줄 회차에서만 갱신돼, 그 사이에 제출한 과제·퀴즈나
    직접 시청한 강의가 다음 회차까지 미완료로 보인다. 실패하면 기존 목록을 그대로 둔다.
    호출자가 scraper_lock을 잡고 있어야 한다.
    """
    try:
        courses = await scraper.fetch_courses()
        details = await scraper.fetch_all_details(courses, concurrency=3)
    except Exception as e:
        logger.warning("세션 점검: 강의 목록 갱신 실패 — 기존 목록 유지: %s", e)
        return
    app_state.courses = courses
    app_state.details = details
    logger.info("세션 점검: 강의 목록 갱신 (과목 %d개)", len(courses))


async def check_session_once() -> None:
    """LMS 세션이 살아있는지 확인해 연결 상태를 갱신하고, 만료를 복구하지 못하면 알린다."""
    from backend.api.state import scraper_lock

    from src.auth.login import _needs_login, ensure_logged_in
    from src.scraper.course_scraper import _DASHBOARD_URL

    scraper = app_state.scraper
    # 스크래핑·브라우저 재시작 중이면 세션을 이미 쓰고 있으므로 이번 회차는 건너뛴다
    if scraper is None or scraper_lock.locked():
        return

    expired = False
    async with scraper_lock:
        if app_state.scraper is not scraper:
            return
        page = await scraper.new_page()
        try:
            await page.goto(_DASHBOARD_URL, wait_until="domcontentloaded", timeout=30_000)
            if not await _needs_login(page):
                scraper.mark_session(True)
                from backend.api.routes.auto import _snapshot_session

                await _snapshot_session()
                # 재생 중에는 건너뛴다 — 재생 후 출석 재검증과 같은 목록을 동시에 스크래핑하지 않도록
                if not app_state.is_playing:
                    await _refresh_course_cache(scraper)
                return
            if scraper.username and scraper.password:
                # 학번/비밀번호가 메모리에 있으면 재로그인으로 회복. 실패는 SSO 장애일 수 있어
                # 연결을 정리하지 않고 disconnect로만 표시한 뒤 다음 회차에 재시도한다.
                scraper.mark_session(await ensure_logged_in(page, scraper.username, scraper.password))
                if not scraper.session_alive and not scraper.session_loss_notified:
                    scraper.session_loss_notified = True
                    await _report_session_loss(app_state.user_id)
                return
            expired = True
        finally:
            await scraper.close_page(page)

    if expired:
        await force_logout_on_session_loss(scraper)


async def session_watchdog_loop(tick: float = _WATCHDOG_TICK_SECONDS) -> None:
    from src.config import Config

    loop = asyncio.get_running_loop()
    last_check = loop.time()
    while True:
        await asyncio.sleep(tick)
        if Config.SESSION_CHECK_ENABLED != "true":
            last_check = loop.time()
            continue
        if loop.time() - last_check < Config.get_session_check_interval_minutes() * 60:
            continue
        last_check = loop.time()
        try:
            await check_session_once()
        except asyncio.CancelledError:
            raise
        except Exception as e:
            # 네트워크 오류 등 일시적 실패는 로그아웃시키지 않는다
            logger.warning("세션 점검 실패 (다음 점검에서 재시도): %s", e)
