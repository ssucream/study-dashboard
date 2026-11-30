"""CourseScraper의 순수 파싱 헬퍼 테스트.

class 문자열은 실제 canvas.ssu.ac.kr Learning X DOM에서 캡처한 값이다.
"""

from src.scraper.course_scraper import (
    _DURATION_RE,
    _is_current_term,
    _parse_attendance_class,
    _parse_completion_class,
)


class TestDurationText:
    def test_under_one_hour(self):
        assert _DURATION_RE.match("02:40")

    def test_one_hour_or_more(self):
        # 1시간 이상 영상은 HH:MM:SS로 렌더링된다 (v26.12.4까지 누락되던 형식)
        assert _DURATION_RE.match("01:02:03")

    def test_date_text_rejected(self):
        # 같은 <p> 안의 시작/마감일 span 텍스트는 길이로 오인하면 안 된다
        assert not _DURATION_RE.match("11월 30일 오후 11:59")
        assert not _DURATION_RE.match("오전 00:00")


class TestParseAttendanceClass:
    def test_attended(self):
        # <span class="xnmb-module_item-meta_data-attendance_status attendance">출석</span>
        assert _parse_attendance_class("xnmb-module_item-meta_data-attendance_status attendance") == "attendance"

    def test_not_attended_is_none_not_attendance(self):
        # <span class="xnmb-module_item-meta_data-attendance_status none">-</span>
        # 기저 클래스명에 "attendance"가 들어 있어도 부분 문자열 오판이 없어야 한다.
        assert _parse_attendance_class("xnmb-module_item-meta_data-attendance_status none") == "none"

    def test_late(self):
        assert _parse_attendance_class("xnmb-module_item-meta_data-attendance_status late") == "late"

    def test_absent(self):
        assert _parse_attendance_class("xnmb-module_item-meta_data-attendance_status absent") == "absent"

    def test_excused(self):
        assert _parse_attendance_class("xnmb-module_item-meta_data-attendance_status excused") == "excused"

    def test_empty(self):
        assert _parse_attendance_class("") == "none"


class TestParseCompletionClass:
    def test_completed(self):
        # <span class="xnmb-module_item-completed completed">완료...</span>
        assert _parse_completion_class("xnmb-module_item-completed completed") == "completed"

    def test_incomplete_not_misread_as_completed(self):
        # <span class="xnmb-module_item-completed incomplete">-</span>
        # "completed"가 기저 클래스명의 부분 문자열이지만 토큰이 아니므로 incomplete여야 한다.
        assert _parse_completion_class("xnmb-module_item-completed incomplete") == "incomplete"

    def test_empty(self):
        assert _parse_completion_class("") == "incomplete"


class TestIsCurrentTerm:
    def test_same_term(self):
        assert _is_current_term("2026년 2학기", "2026년 2학기")

    def test_previous_term_excluded(self):
        assert not _is_current_term("2026년 1학기", "2026년 2학기")

    def test_same_year_non_regular_included(self):
        # 실제 STUDENT_PLANNER_COURSES의 비교과 과목 term 값
        assert _is_current_term("비정규과정(2026)", "2026년 2학기")

    def test_other_year_non_regular_excluded(self):
        assert not _is_current_term("비정규과정(2025)", "2026년 2학기")


class _FakePage:
    async def close(self):
        pass


class _Course:
    long_name = "과목"


class _FakeContext:
    async def new_page(self):
        return _FakePage()


def _make_scraper(fetch):
    from src.scraper.course_scraper import CourseScraper

    scraper = CourseScraper("u", "p")
    scraper._context = _FakeContext()
    scraper._fetch_lectures_on = fetch
    return scraper


async def test_fetch_all_details_retries_once_on_timeout(tmp_path):
    from playwright.async_api import TimeoutError as PlaywrightTimeoutError

    calls = []

    async def fetch(page, course):
        calls.append(course)
        if len(calls) == 1:
            raise PlaywrightTimeoutError("Timeout 30000ms exceeded")
        return "detail"

    results = await _make_scraper(fetch).fetch_all_details([_Course()])
    assert results == ["detail"]
    assert len(calls) == 2
    assert not (tmp_path / "logs").exists()  # 재시도 성공 시 에러 로그를 남기지 않는다


async def test_fetch_all_details_gives_up_after_second_timeout(tmp_path):
    from playwright.async_api import TimeoutError as PlaywrightTimeoutError

    calls = []

    async def fetch(page, course):
        calls.append(course)
        raise PlaywrightTimeoutError("Timeout 30000ms exceeded")

    results = await _make_scraper(fetch).fetch_all_details([_Course()])
    assert results == [None]
    assert len(calls) == 2
    assert len(list((tmp_path / "logs").glob("*_scraper_error.log"))) == 1


async def test_fetch_all_details_does_not_retry_other_errors():
    calls = []

    async def fetch(page, course):
        calls.append(course)
        raise RuntimeError("iframe을 찾을 수 없습니다.")

    assert await _make_scraper(fetch).fetch_all_details([_Course()]) == [None]
    assert len(calls) == 1
