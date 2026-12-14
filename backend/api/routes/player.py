import asyncio
import contextlib
from pathlib import Path

from backend.api.auth_dep import require_lms
from backend.api.state import PlaybackProgress, app_state
from backend.api.task_manager import ManagedTask, task_manager
from backend.api.validators import validate_lecture_url
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, field_validator

from src import event_log

router = APIRouter()


class PlayRequest(BaseModel):
    course_id: str
    lecture_url: str
    lecture_title: str
    week_label: str = ""

    _validate_lecture_url = field_validator("lecture_url")(validate_lecture_url)


def _sync_progress(state) -> None:
    app_state.playback.current = state.current
    app_state.playback.duration = state.duration
    app_state.playback.ended = state.ended
    app_state.playback.error = state.error


def _mark_lecture_completed(course_id: str, lecture_url: str, attendance: str | None = None) -> bool:
    """Cached course details에서 완료된 강의를 즉시 반영한다.

    attendance는 재검증(재스크래핑)이 읽은 LMS 출석 상태다. 주면 함께 반영해
    대시보드 출석 칸이 다음 갱신까지 "-"로 남지 않게 한다.
    """
    course_idx = next((i for i, course in enumerate(app_state.courses) if course.id == course_id), None)
    if course_idx is None or course_idx >= len(app_state.details):
        return False

    detail = app_state.details[course_idx]
    if not detail:
        return False

    for week in detail.weeks:
        for lecture in week.lectures:
            if lecture.full_url == lecture_url or lecture.item_url == lecture_url:
                lecture.completion = "completed"
                if attendance:
                    lecture.attendance = attendance
                return True
    return False


def _verification_metadata(state) -> dict:
    """이벤트 로그 metadata에 담을 출석 검증 신호 묶음 (auto.py와 공유)."""
    ratio = state.lms_progress_ratio
    return {
        "verified": state.verified,
        "lms_completion": state.lms_completion,
        "lms_attendance": state.lms_attendance,
        "progress_reported": state.progress_reported,
        "lms_progress_ratio": round(ratio, 3) if ratio is not None else None,
        "watched_source": state.watched_source,
        "verify_attempts": state.verify_attempts,
    }


def _write_playback_log(title: str, lecture_url: str, error: str, log_buffer: list[str]) -> str | None:
    """웹 재생 실패 로그를 파일로 남기고 경로를 반환한다."""
    try:
        from src.logger import close_error_logger, get_error_logger

        logger, log_path = get_error_logger("web_play")
        logger.info(f"강의: {title}")
        logger.info(f"URL: {lecture_url}")
        logger.info(f"오류: {error}")
        logger.info("--- 재생 로그 ---")
        for line in log_buffer:
            logger.info(line)
        close_error_logger(logger)
        return str(Path(log_path).resolve())
    except Exception:
        return None


async def _notify_playback_complete(course_name: str, week_label: str, lecture_title: str) -> None:
    """텔레그램 재생 완료 알림. 설정 미완성이면 무시."""
    from contextlib import suppress

    from src.config import Config
    from src.notifier import telegram_notifier

    if not Config.should_notify("playback"):
        return
    with suppress(Exception):
        await asyncio.get_running_loop().run_in_executor(
            None,
            telegram_notifier.notify_playback_complete,
            Config.TELEGRAM_BOT_TOKEN,
            Config.TELEGRAM_CHAT_ID,
            course_name,
            week_label,
            lecture_title,
        )


async def _notify_playback_error(course_name: str, week_label: str, lecture_title: str, failed: bool = True) -> None:
    """텔레그램 재생 실패 알림. 설정 미완성이면 무시."""
    from contextlib import suppress

    from src.config import Config
    from src.notifier import telegram_notifier

    if not Config.should_notify("error"):
        return
    with suppress(Exception):
        await asyncio.get_running_loop().run_in_executor(
            None,
            telegram_notifier.notify_playback_error,
            Config.TELEGRAM_BOT_TOKEN,
            Config.TELEGRAM_CHAT_ID,
            course_name,
            week_label,
            lecture_title,
            failed,
        )


def _schedule_auto_download(req: PlayRequest, course, play_task_id: str) -> None:
    """재생 완료 후 자동 다운로드 task를 백그라운드로 생성한다."""
    from src.downloader.pipeline import run_download_from_config

    async def run(managed: ManagedTask) -> dict:
        def on_stage(stage: str, message: str, progress_pct: float | None = None) -> None:
            managed.update(stage=stage, message=message, progress_pct=progress_pct)

        # 재생에 쓴 page의 잔여 SPA 상태를 물려받지 않도록 전용 page를 쓴다.
        page = await app_state.scraper.new_page()
        try:
            return await run_download_from_config(
                page=page,
                lecture_url=req.lecture_url,
                lecture_title=req.lecture_title,
                week_label=req.week_label,
                course_name=course.long_name,
                on_stage=on_stage,
            )
        finally:
            with contextlib.suppress(Exception):
                await app_state.scraper.close_page(page)

    managed = task_manager.create(
        "download",
        run,
        metadata={
            "course_id": req.course_id,
            "course_name": course.long_name,
            "lecture_title": req.lecture_title,
            "week_label": req.week_label,
            "source_play_task_id": play_task_id,
        },
    )
    app_state.auto_download_task_id = managed.id


@router.post("/play")
async def start_play(req: PlayRequest):
    require_lms()
    if app_state.is_playing:
        raise HTTPException(status_code=409, detail="이미 재생 중입니다.")
    if app_state.auto.enabled:
        raise HTTPException(status_code=409, detail="자동 모드 실행 중에는 수동 재생을 시작할 수 없습니다.")

    course = next((c for c in app_state.courses if c.id == req.course_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="과목을 찾을 수 없습니다.")

    from src.player.background_player import SESSION_LOST_ERROR, PlaybackState, play_lecture

    app_state.current_lecture_title = req.lecture_title
    app_state.current_lecture_url = req.lecture_url
    app_state.current_week_label = req.week_label
    app_state.current_course_name = course.long_name
    app_state.current_course_id = course.id
    app_state.playback = PlaybackProgress(status="playing")
    app_state.auto_download_task_id = None
    app_state.is_playing = True
    log_buffer: list[str] = []

    def on_progress(state: PlaybackState):
        _sync_progress(state)
        if not state.error:
            app_state.playback.status = "playing"

    async def verify_fn() -> tuple[str, str] | None:
        """재생 후 LMS 목록을 재스크래핑해 출석 반영 여부를 확인한다."""
        if app_state.scraper is None:
            return None
        return await app_state.scraper.fetch_item_status(course, req.lecture_url)

    async def run(managed: ManagedTask):
        managed.update(stage="playing", message=req.lecture_title)
        # 수동 재생도 전용 page를 쓴다. 메인 page에 init script를 누적시키면
        # 이후 자동모드·스크래핑에도 오염이 남는다.
        play_page = None
        try:
            play_page = await app_state.scraper.new_page()
            final_state = await play_lecture(
                play_page,
                req.lecture_url,
                on_progress=on_progress,
                debug=True,
                log_fn=log_buffer.append,
                verify_fn=verify_fn,
            )
            _sync_progress(final_state)
            if final_state.error == SESSION_LOST_ERROR and app_state.scraper:
                app_state.scraper.mark_session(False)

            # 수동 재생은 사용자가 의도적으로 1회 실행하는 경로다. 재스크래핑에서 출석
            # 미반영이 확정돼도 완료 처리와 후처리(자동 다운로드)는 그대로 진행하고 경고만
            # 남긴다. 파이프라인을 막는 토큰 낭비 차단 논리는 매 사이클 반복하는 자동 모드
            # 전용이며, 수동 경로는 억제 원장에도 기록하지 않는다 (계획 2-4).
            if final_state.ended and final_state.verified is False:
                app_state.playback.warning = final_state.error
                final_state.error = None
                app_state.playback.error = None

            if final_state.cancelled:
                app_state.playback.status = "stopped"
                app_state.playback.error = None
                managed.update(status="cancelled", stage="stopped", message="재생이 중지되었습니다.")
                event_log.record_event(
                    event_type="player",
                    action="play_stop",
                    status="cancelled",
                    actor_user_id=app_state.user_id or None,
                    target_type="lecture",
                    course_id=req.course_id,
                    course_name=course.long_name,
                    lecture_title=req.lecture_title,
                    lecture_url=req.lecture_url,
                    week_label=req.week_label,
                    message="재생이 중지되었습니다.",
                    metadata={"task_id": managed.id},
                )
            elif final_state.error:
                app_state.playback.status = "error"
                app_state.playback.log_path = _write_playback_log(
                    req.lecture_title,
                    req.lecture_url,
                    final_state.error,
                    log_buffer,
                )
                managed.update(status="failed", stage="error", error=final_state.error)
                event_log.record_event(
                    event_type="player",
                    action="play_failed",
                    status="failed",
                    actor_user_id=app_state.user_id or None,
                    target_type="lecture",
                    course_id=req.course_id,
                    course_name=course.long_name,
                    lecture_title=req.lecture_title,
                    lecture_url=req.lecture_url,
                    week_label=req.week_label,
                    error_code="playback_error",
                    error_message=final_state.error,
                    log_path=app_state.playback.log_path,
                    metadata={"task_id": managed.id, **_verification_metadata(final_state)},
                )
                await _notify_playback_error(course.long_name, req.week_label, req.lecture_title)
            elif final_state.ended:
                app_state.playback.status = "completed"
                updated = _mark_lecture_completed(req.course_id, req.lecture_url, final_state.lms_attendance)
                if not updated:
                    app_state.playback.refresh_recommended = True
                managed.update(result={"playback_status": "completed"})
                event_log.record_event(
                    event_type="player",
                    action="play_complete",
                    status="success",
                    actor_user_id=app_state.user_id or None,
                    target_type="lecture",
                    course_id=req.course_id,
                    course_name=course.long_name,
                    lecture_title=req.lecture_title,
                    lecture_url=req.lecture_url,
                    week_label=req.week_label,
                    message="재생이 완료되었습니다.",
                    metadata={
                        "task_id": managed.id,
                        "cache_updated": updated,
                        **_verification_metadata(final_state),
                    },
                )
                if app_state.playback.warning:
                    event_log.record_event(
                        event_type="player",
                        action="attendance_not_recorded",
                        status="warning",
                        actor_user_id=app_state.user_id or None,
                        target_type="lecture",
                        course_id=req.course_id,
                        course_name=course.long_name,
                        lecture_title=req.lecture_title,
                        lecture_url=req.lecture_url,
                        week_label=req.week_label,
                        error_code="attendance_not_recorded",
                        error_message=app_state.playback.warning,
                        message="재생은 완료됐지만 LMS 출석이 확인되지 않았습니다.",
                        metadata={"task_id": managed.id, **_verification_metadata(final_state)},
                    )
                await _notify_playback_complete(course.long_name, req.week_label, req.lecture_title)
                from src.config import Config

                if Config.DOWNLOAD_ENABLED == "true" and Config.AUTO_DOWNLOAD_AFTER_PLAY == "true":
                    _schedule_auto_download(req, course, managed.id)
            else:
                app_state.playback.status = "stopped"
                managed.update(status="cancelled", stage="stopped", message="재생이 완료되지 않았습니다.")
                event_log.record_event(
                    event_type="player",
                    action="play_stop",
                    status="cancelled",
                    actor_user_id=app_state.user_id or None,
                    target_type="lecture",
                    course_id=req.course_id,
                    course_name=course.long_name,
                    lecture_title=req.lecture_title,
                    lecture_url=req.lecture_url,
                    week_label=req.week_label,
                    message="재생이 완료되지 않았습니다.",
                    metadata={"task_id": managed.id},
                )
                await _notify_playback_error(course.long_name, req.week_label, req.lecture_title, failed=False)
        except asyncio.CancelledError:
            app_state.playback.status = "stopped"
            app_state.playback.error = None
            event_log.record_event(
                event_type="player",
                action="play_stop",
                status="cancelled",
                actor_user_id=app_state.user_id or None,
                target_type="lecture",
                course_id=req.course_id,
                course_name=course.long_name,
                lecture_title=req.lecture_title,
                lecture_url=req.lecture_url,
                week_label=req.week_label,
                message="재생 작업이 취소되었습니다.",
                metadata={"task_id": managed.id},
            )
            raise
        except Exception as e:
            app_state.playback.status = "error"
            app_state.playback.error = str(e)
            app_state.playback.log_path = _write_playback_log(
                req.lecture_title,
                req.lecture_url,
                str(e),
                log_buffer,
            )
            managed.update(status="failed", stage="error", error=str(e))
            event_log.record_event(
                event_type="player",
                action="play_failed",
                status="failed",
                actor_user_id=app_state.user_id or None,
                target_type="lecture",
                course_id=req.course_id,
                course_name=course.long_name,
                lecture_title=req.lecture_title,
                lecture_url=req.lecture_url,
                week_label=req.week_label,
                error_code=type(e).__name__,
                error_message=str(e),
                log_path=app_state.playback.log_path,
                metadata={"task_id": managed.id},
            )
            await _notify_playback_error(course.long_name, req.week_label, req.lecture_title)
        finally:
            app_state.is_playing = False
            if play_page is not None:
                with contextlib.suppress(Exception):
                    await app_state.scraper.close_page(play_page)

    managed = task_manager.create(
        "player",
        run,
        metadata={
            "course_id": req.course_id,
            "lecture_title": req.lecture_title,
            "week_label": req.week_label,
        },
    )
    app_state.play_task = managed.task
    app_state.play_task_id = managed.id

    event_log.record_event(
        event_type="player",
        action="play_start",
        status="started",
        actor_user_id=app_state.user_id or None,
        target_type="lecture",
        course_id=req.course_id,
        course_name=course.long_name,
        lecture_title=req.lecture_title,
        lecture_url=req.lecture_url,
        week_label=req.week_label,
        message="재생을 시작했습니다.",
        metadata={"task_id": managed.id},
    )

    return {"started": True, "lecture": req.lecture_title, "task_id": managed.id}


@router.post("/stop")
async def stop_play():
    task_id = app_state.play_task_id
    if app_state.play_task_id:
        await task_manager.cancel(app_state.play_task_id)
    elif app_state.play_task and not app_state.play_task.done():
        app_state.play_task.cancel()
    app_state.play_task_id = None
    # is_playing은 여기서 곧바로 False로 두지 않는다 — task_manager.cancel()이 3초 안에
    # 정리를 못 끝내면 Playwright cleanup이 실행 중인 채로 재생 재시도가 가능해진다.
    # 실제 정리 완료 시점은 run()의 finally 블록(player.py)이 신뢰 가능한 단일 소스다.
    app_state.playback.status = "stopped"
    app_state.playback.error = None
    event_log.record_event(
        event_type="player",
        action="play_stop_request",
        status="requested",
        actor_user_id=app_state.user_id or None,
        target_type="lecture",
        course_id=app_state.current_course_id or None,
        course_name=app_state.current_course_name or None,
        lecture_title=app_state.current_lecture_title or None,
        lecture_url=app_state.current_lecture_url or None,
        week_label=app_state.current_week_label or None,
        message="재생 중지 요청",
        metadata={"task_id": task_id},
    )
    return {"stopped": True}


@router.get("/status")
async def get_status():
    pb = app_state.playback
    return {
        "is_playing": app_state.is_playing,
        "course_name": app_state.current_course_name,
        "course_id": app_state.current_course_id or None,
        "lecture_title": app_state.current_lecture_title or None,
        "lecture_url": app_state.current_lecture_url or None,
        "week_label": app_state.current_week_label or None,
        "current": pb.current,
        "duration": pb.duration,
        "progress_pct": pb.progress_pct,
        "ended": pb.ended,
        "error": pb.error,
        "status": pb.status,
        "log_path": pb.log_path,
        "refresh_recommended": pb.refresh_recommended,
        "warning": pb.warning,
        "task_id": app_state.play_task_id,
        "auto_download_task_id": app_state.auto_download_task_id,
    }
