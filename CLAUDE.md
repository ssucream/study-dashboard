# study-dashboard: Learning X 백그라운드 학습 도구

숭실대학교 Canvas Learning X(canvas.ssu.ac.kr)의 강의 영상을 Docker 컨테이너 기반 웹 대시보드에서
백그라운드로 재생(출석 처리)하거나 다운로드/변환/요약할 수 있는 도구.

## 실행 방법

`docker-compose.yml` 기본값은 Docker Hub 이미지(`igor0670/study-dashboard-{backend,frontend}`)를
pull해서 실행하는 배포용 구성이다. 소스를 직접 수정하며 개발할 때는 각 서비스의 `image:` 줄을
지우고 바로 아래 주석 처리된 `build:` 섹션(및 소스 볼륨 마운트)의 주석을 해제해야 한다.

```bash
# 배포용 (기본값) — Docker Hub 이미지 pull
docker compose pull
docker compose up -d

# 로컬 개발용 — docker-compose.yml의 image:를 build:로 먼저 교체한 뒤
docker compose up --build      # 이미지 재빌드 후 실행
```

- 웹 대시보드(backend + frontend 2서비스) 구조이므로 `run --rm`이 아니라 `up`으로 실행
- 로컬 빌드 모드로 전환 시 `src/`, `backend/`, `frontend/index.html`·`js/`·`nginx.conf`를 볼륨 마운트하면
  코드 수정 후 재빌드 없이 반영됨 (uvicorn `--reload`)
- 다운로드 파일은 `./downloads/`에 저장됨 (컨테이너 내 `/downloads`)
- 설정 DB는 `./db/app.db`에 영속화됨 (컨테이너 내 `/db/app.db`)
- HTTPS 접속을 위한 자체 서명 인증서가 없으면 `scripts/generate-local-cert.sh`로 최초 1회 생성
- 태그(`v*`) push 시 `.github/workflows/release.yml`이 backend/frontend 이미지를 Docker Hub에 빌드·푸시하고
  GitHub Release를 생성한다. Docker Hub 계정 인증은 저장소 secret(`DOCKERHUB_USERNAME`/`DOCKERHUB_TOKEN`)로 처리
- Whisper 모델은 named volume(`whisper-cache`)에 캐시되어 컨테이너를 다시 만들어도 재다운로드 불필요
- Playwright Chromium은 이미지의 `/opt/ms-playwright`에 고정 설치한다. 볼륨에 두면 오래된 볼륨이
  새 이미지의 브라우저를 가려 실행이 실패하므로 볼륨을 쓰지 않는다
- 실행 환경은 Docker로만 고정하며 `linux/amd64`·`linux/arm64` 둘 다 동작해야 한다

## 개발 환경 설정

의존성 추가 시 `pyproject.toml` 수정 후 `docker compose build`로 재빌드.

torch는 `pyproject.toml`에 포함하지 않음 — Dockerfile에서 CPU wheel로 직접 설치.

## 절대 건드리면 안 되는 것들

- **Playwright headless Chromium 유지**: 시스템 Chrome 경로 하드코딩 금지. Docker에서는 Playwright 내장 Chromium만 사용.
- **데스크톱 GUI 의존성 추가 금지**: flet, PyQt5 등 데스크톱 GUI 라이브러리 사용 금지. 백엔드는 headless, UI는 웹 대시보드(nginx + 정적 프론트) 전용.
- **비디오 셀렉터**: `video.vc-vplay-video1`(UniPlayer 1.x) / `video#vp1-video1_html5_api`(2.x)로 영상 URL 추출.
  2.x는 같은 요소로 `intro.mp4`를 먼저 재생하므로 인트로 src는 본 영상으로 취급하지 않는다. 변경 시 Learning X 쪽 변경 확인 필요.
- **SQLite 설정 저장소만 사용**: `.env` 기반 설정은 제거됨. 신규 설정 항목은 DB와 웹 설정 화면(`backend/api/routes/settings.py` + `frontend/js/settings.js`)에만 추가할 것.

## 설계 의도

- **STT 엔진**: faster-whisper (CTranslate2 기반, torch 불필요). base 모델이 기본값.
- **요약 엔진**: Gemini / OpenAI / OpenRouter / 숭실대 API Gateway(`ssu`, OpenAI 호환 `factchat-cloud.mindlogic.ai/v1/gateway`) 중 선택 (provider: `AI_AGENT`). 키는 DB에서 암호화 로드.
- **설정 저장소**: SQLite (`db/app.db`) — `crypto.py`로 민감값 암호화 후 저장.
- **다운로드 경로**: 컨테이너 내 `/downloads` — 기본 compose에서 호스트 `./downloads`를 마운트.
- **출력 파일**: mp4(영상), mp3(음성, ffmpeg 변환), txt(STT 결과), `_summarized.txt`(요약).
- **백그라운드 재생**: video DOM 폴링(Plan A) + 진도 API 직접 호출(Plan B). Plan A 실패 시 자동 전환.
- **재생 성공 판정**: 스크래핑한 `completion`/`attendance`가 **단일 진실 소스**다. 재생이 끝나면
  `CourseScraper.fetch_item_status()`로 강의 목록을 재스크래핑해(3회, backoff 5/15/30초) 출석
  반영을 확인하고, 미반영이 확정되면(`verified=False`) 후처리 파이프라인을 실행하지 않는다.
  `background_player`는 `CourseScraper`를 import하지 않고 `verify_fn` 콜백으로 주입받는다.
  검증 불가(`verified=None`)는 실패가 아니다 — 요약 누락을 막기 위해 파이프라인을 실행하고,
  무한 반복은 억제 원장이 차단한다. 브라우저 크래시·타임아웃 같은 **일시적 재생 오류**는
  출석 미반영과 구분해 `play_failed`로 기록하고 억제 카운트에 넣지 않는다.
  수동 재생은 `verified=False`여도 완료 처리·후처리를 진행하고 경고만 남긴다
  (사용자가 의도적으로 1회 실행하는 경로라 토큰 낭비 차단 대상이 아니다).
  출석 인정(`attendance`/`late`/`excused`) 상태면 `module_item-completed`가 아직 `incomplete`여도
  자동 모드가 재생 대상에서 제외한다 (`LectureItem.needs_watch`). 재검증 성공 판정과
  `needs_watch`는 동일한 상수 `src/scraper/models.py:ATTENDED_STATUSES`를 공유한다.
- **페이지 격리**: 자동 모드와 수동 재생 모두 강의마다 `scraper.new_page()`로 새 Playwright
  page를 열고 끝나면 `close_page()`로 폐기한다. 같은 탭을 재사용하면 `add_init_script`와 SPA
  잔여 상태가 누적돼 사이클당 첫 강의만 출석 처리되던 버그가 재발한다.
- **재시도 억제**: `src/playback_ledger.py` — 출석 미반영이 `AUTO_MAX_RETRY_PER_LECTURE`회
  반복되면 자동 모드 pending에서 제외하고 텔레그램으로 1회 알린다. 웹 UI에서 해제 가능.
  LMS 연결 해제(`lms.disconnect()`)는 실행 중이던 자동 재생 task는 취소하지만 `AUTO_ENABLED` 지속 상태는 끄지 않으므로,
  다시 연결하면 `resume_persisted_auto()`가 즉시 같은 강의를 다시 시도할 수 있다. 재생 도중
  취소(`asyncio.CancelledError`)되면 `RESULT_INTERRUPTED`를 기록해 억제 카운트에는 넣지 않되
  `_INTERRUPT_COOLDOWN_SECONDS`(5분) 동안 pending에서 제외한다 — 연결/해제가 짧은 시간
  안에 반복돼도 완주하지 못한 같은 강의만 계속 재시도하는 것처럼 보이는 문제를 막기 위함.
- **자동 모드**: `backend/api/routes/auto.py` — 미완료 강의 일괄 재생 + 스케줄 실행.
  자동 루프는 `app_state.scraper`(LMS 연결로 생성되는 프로세스 메모리 싱글턴)에 의존하므로,
  백엔드가 재시작되면(재배포·크래시·호스트 재부팅) 이 루프도 함께 사라진다. 학번/비밀번호는
  DB에 저장하지 않으므로 자격증명으로 자동 로그인해 되살릴 수는 없다 — 대신 LMS 연결 성공 시
  Playwright 세션 쿠키(storage_state)를 암호화해 저장해두고(`Config.save_session_state`),
  `backend/main.py`의 `_resume_auto_from_saved_session()`이 부팅 시 그 쿠키로 로그인 없이
  세션을 복원해본다. 쿠키가 이미 만료됐으면 조용히 포기하고 텔레그램으로만 알린 뒤 기존처럼
  수동 로그인을 기다린다. 자동 루프가 주기적으로 브라우저를 재시작할 때마다
  `_snapshot_session()`으로 쿠키를 다시 저장해 최신 상태를 유지하고, 명시적 LMS 연결 해제 시에는
  `Config.clear_session_state()`로 저장된 쿠키까지 지워 다음 재개는 반드시 수동 로그인을
  거치게 한다. 쿠키 탈취 시 비밀번호 없이도 세션을 하이재킹할 수 있다는 트레이드오프가 있다.
- **대시보드 로그인과 LMS 연결의 분리**: 대시보드 접속은 앱 전용 비밀번호(`backend/api/routes/auth.py`)로,
  LMS 계정은 설정 화면의 LMS 계정 카드(`backend/api/routes/lms.py`)로 따로 다룬다. 대시보드 세션은 브라우저별
  쿠키이고 발급 12시간 뒤 만료되며 메모리 전용이라 백엔드 재시작 시 사라진다. 대시보드 로그아웃·만료는 LMS
  연결과 자동 모드를 건드리지 않는다. 최초 접속 시 비밀번호(8자 이상, 영문 대·소문자·숫자·특수문자 모두 포함)를 지정하고 scrypt 해시만 DB에 저장한다
  (분실 시 DB의 `APP_PASSWORD_HASH`를 비우면 다시 지정할 수 있다).
  `require_login`은 `backend/main.py`가 auth 외 모든 라우터에 걸고, LMS가 필요한 라우트만 `require_lms()`(409)를
  부른다. **401은 대시보드 로그인 만료에만 쓴다** — 프런트가 401을 받으면 로그인 화면으로 보낸다.
  connection/disconnect 표시는 `CourseScraper.session_alive`(마지막으로 확인한 LMS 세션 상태)를 따른다.
- **세션 주기 점검**: `backend/api/session_guard.py:session_watchdog_loop()` — lifespan에서 1분마다 깨어나
  `SESSION_CHECK_ENABLED`/`SESSION_CHECK_INTERVAL_MINUTES`(30~360분, 30분 단위) 설정에 따라
  새 page로 대시보드에 접속해 세션을 확인한다(keepalive 겸용). 살아있으면 쿠키를 재저장하고
  (재생 중이 아니면) 대시보드 과목·강의 목록(`app_state.courses/details`)도 다시 스크래핑해
  스케줄 회차 사이에도 제출·시청 상태가 반영되게 한다(실패 시 기존 목록 유지).
  만료 시 학번/비밀번호가 메모리에 있으면 재로그인하고, 실패하면 disconnect로 표시한 뒤 텔레그램으로 1회 알리고
  다음 회차에 재시도한다. 없으면(쿠키 복원 세션) `force_logout_on_session_loss()`로 LMS 연결만 해제하고 알린다.
  `scraper_lock`이 잡혀 있으면 그 회차는 건너뛰고, 접속 오류는 연결을 해제하지 않는다.
- **마감 알림**: `src/notifier/deadline_checker.py` — LMS 연결 직후 마감 임박 항목 텔레그램 알림.
  대상은 대시보드의 "재생 필요/제출 필요"와 동일한 `LectureItem.needs_watch`(미시청 영상)/
  `needs_submission`(미제출 과제·퀴즈)뿐이다. 기타·파일·위키·Zoom·토론은 완료 처리할 방법이
  없어 영원히 `incomplete`로 남으므로 대상에서 제외한다.
- **버전 체크**: `src/updater.py` — 과목 목록 로딩과 병렬로 GitHub 최신 버전 확인.
- **예상 문제**: `src/quiz/` — 요약본·STT·업로드 강의자료(PDF/PPTX/DOCX)로 예상 문제 생성·채점. AI 호출은 `summarizer.generate_text()` 재사용. 객관식은 로컬 채점, 주관식은 채점기준+답안을 LLM 1회 호출. 문제셋/문항/풀이 이력은 SQLite(`quiz_sets`/`quiz_questions`/`quiz_attempts`).
- **백그라운드 Task**: `backend/api/task_manager.py` — 다운로드/재생/자동모드 Task 생명주기 관리 및 SQLite 영속화.

## 프로젝트 구조

```
study-dashboard/
├── docker-compose.yml                    # backend + frontend 2서비스
├── backend/                              # FastAPI REST/WebSocket API
│   ├── Dockerfile
│   ├── main.py                           # 앱 진입점 — 라우터 등록, lifespan(DB init·Config.load·Task 복원)
│   └── api/
│       ├── auth_dep.py                   # 대시보드 세션 쿠키 + require_login/require_lms
│       ├── state.py                      # LMS 세션(scraper) 프로세스 싱글턴
│       ├── task_manager.py               # 다운로드/재생/자동모드 Task 생명주기 + SQLite 영속화
│       ├── summary_store.py              # 요약 마크다운 파일 저장/조회
│       ├── validators.py
│       └── routes/
│           ├── auth.py                   # 대시보드 비밀번호 설정/로그인/로그아웃
│           ├── lms.py                    # LMS 계정 연결/해제/상태
│           ├── courses.py                # 과목/주차/강의 목록
│           ├── player.py                 # 단일 강의 재생 + 후처리 파이프라인
│           ├── auto.py                   # 자동 모드 (일괄 재생 + 스케줄)
│           ├── settings.py               # 설정 조회/저장
│           ├── summaries.py              # 요약 열람
│           ├── quiz.py                   # 예상 문제 생성/풀이/채점 + 강의자료 업로드
│           ├── tasks.py                  # Task 목록/취소/재시도, 다운로드·STT·요약
│           ├── logs.py                   # 행위 로그 조회
│           ├── deadline.py               # 마감 임박 조회/알림
│           └── ws.py                     # WebSocket (진행 상황 push)
├── src/                                  # 도메인 로직 (backend가 import)
│   ├── config.py                         # 설정 로드/저장 (SQLite 기반)
│   ├── crypto.py                         # 계정/API 키 암호화·복호화
│   ├── db.py                             # SQLite 초기화/마이그레이션
│   ├── event_log.py                      # 행위 로그 기록
│   ├── playback_ledger.py                # 재생 재시도 억제 원장 (반복 실패 강의 pending 제외)
│   ├── logger.py                         # 로깅 설정 / 스크래퍼 에러 로거
│   ├── updater.py                        # GitHub 최신 버전 확인
│   ├── auth/login.py                     # Playwright 로그인 처리 (SSO 사이트 선택 포함)
│   ├── scraper/
│   │   ├── course_scraper.py             # 과목/주차/강의 목록 스크래핑
│   │   └── models.py                     # Course, LectureItem, Week 등 데이터 모델
│   ├── player/background_player.py       # 백그라운드 재생 (출석용, Plan A/B)
│   ├── downloader/
│   │   ├── pipeline.py                   # 다운로드→변환→STT→요약 파이프라인
│   │   └── video_downloader.py           # 영상 URL 추출 + HTTP 스트리밍 다운로드
│   ├── converter/audio_converter.py      # mp4 → mp3 (ffmpeg)
│   ├── stt/transcriber.py                # faster-whisper STT
│   ├── summarizer/summarizer.py          # Gemini/OpenAI/OpenRouter/숭실대 요약 + generate_text() 공용 진입점
│   ├── quiz/                             # 예상 문제 생성·채점
│   │   ├── materials.py                  # PDF/PPTX/DOCX 텍스트 추출
│   │   ├── material_store.py             # 업로드 강의자료 파일 저장/조회
│   │   ├── source_collector.py           # 요약본+STT+자료 → 컨텍스트 병합
│   │   ├── generator.py                  # 문제 생성 (JSON 스키마 강제)
│   │   ├── grader.py                     # 객관식 로컬 채점 / 주관식 LLM 채점
│   │   ├── store.py                      # 문제셋/문항/풀이 이력 SQLite CRUD
│   │   └── models.py                     # QuizQuestion, QuizSet, GradeResult
│   └── notifier/
│       ├── deadline_checker.py           # 마감 임박 항목 감지
│       └── telegram_notifier.py          # 텔레그램 알림 전송
├── frontend/                             # nginx 정적 서빙 + /api 프록시 (HTTPS)
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── index.html
│   └── js/                               # 바닐라 ES 모듈
│       ├── app.js                        # 진입점, 라우팅, 대시보드
│       ├── api.js                        # fetch 래퍼
│       ├── state.js                      # 클라이언트 상태
│       ├── settings.js                   # 설정 화면
│       ├── modals.js                     # STT/요약 모달
│       ├── summaries.js                  # 요약 열람
│       ├── quiz.js                       # 예상 문제 생성/풀이/채점 화면
│       ├── logs.js                       # 로그 뷰
│       ├── markdown.js                   # 마크다운 렌더러
│       └── utils.js
├── db/app.db                             # 설정 DB (호스트 ./db → 컨테이너 /db 볼륨 마운트)
├── downloads/                            # 다운로드/변환/요약 산출물 + 예상 문제용 업로드 자료(materials/) (호스트 ./downloads → 컨테이너 /downloads)
├── certs/                                # 로컬 HTTPS 인증서
└── docs/                                 # 기술 문서 (lms-analysis, https-local, telegram-setup)
```

## 설정 DB 스키마 (SQLite)

`db/app.db` — `src/crypto.py`로 민감값 암호화 저장.

```sql
-- 설정 key-value 저장소 (.env 대체)
CREATE TABLE settings (
    key        TEXT PRIMARY KEY,
    value      TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- event_logs:  행위 로그 (src/event_log.py)
-- tasks:       완료/실패 백그라운드 Task 이력 (backend/api/task_manager.py)

-- 재생 재시도 억제 원장 (src/playback_ledger.py, 스키마는 src/db.py._ensure_schema)
CREATE TABLE IF NOT EXISTS playback_attempts (
    course_id       TEXT NOT NULL,
    lecture_url     TEXT NOT NULL,
    course_name     TEXT NOT NULL DEFAULT '',
    lecture_title   TEXT NOT NULL DEFAULT '',
    week_label      TEXT NOT NULL DEFAULT '',
    attempt_count   INTEGER NOT NULL DEFAULT 0,
    last_result     TEXT NOT NULL DEFAULT '',   -- verified | unverified | failed | error | interrupted
    last_error      TEXT,
    last_attempt_at TEXT NOT NULL,
    suppressed      INTEGER NOT NULL DEFAULT 0, -- 1이면 자동모드 pending에서 제외
    suppressed_at   TEXT,
    notified        INTEGER NOT NULL DEFAULT 0, -- 텔레그램 1회 알림 발송 여부
    PRIMARY KEY (course_id, lecture_url)
);

-- 예상 문제 (src/quiz/store.py, 스키마는 src/db.py._ensure_schema)
-- quiz_sets:      문제셋 메타 (과목/주차범위/유형별 개수/생성일)
-- quiz_questions: 문항 (유형/지문/보기/정답/채점기준/해설) — 생성 시점에 확정
-- quiz_attempts:  풀이 이력 (답안/문항별 채점결과/총점)

-- 향후 확장 예정
-- download_history: 다운로드 이력
-- lecture_cache:    스크래핑 캐시 (재시작 시 재사용)
```

민감 키 목록 (저장 시 반드시 `encrypt()` 적용):
`GOOGLE_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `SSU_API_KEY`, `TELEGRAM_BOT_TOKEN`, `LMS_SESSION_STATE`
(로그인 세션 쿠키 — 자동 모드 무인 재개용. 학번/비밀번호 자체는 여전히 저장하지 않는다)

## 설정 항목

| 키 | 설명 | 예시 |
|----|------|------|
| `LMS_USER_ID` | 학번 (메모리 세션 전용, DB 저장 금지) | — |
| `LMS_PASSWORD` | 비밀번호 (메모리 세션 전용, DB 저장 금지) | — |
| `APP_PASSWORD_HASH` | 대시보드 비밀번호의 scrypt 해시 (최초 접속 시 지정, 앱이 관리) | — |
| `PLAYBACK_VERIFY_ENABLED` | 재생 완료 후 LMS 강의 목록 재스크래핑으로 출석 반영 재검증 (비상 스위치). **재검증만** 끈다 — `_extract_watched_seconds` 우선순위와 `total_page` 산출 변경은 되돌리지 않으므로, 그 롤백은 해당 커밋 revert가 필요하다 | `true` / `false` |
| `SESSION_CHECK_ENABLED` | LMS 세션 주기 점검 (만료 시 텔레그램 알림) | `true` / `false` |
| `SESSION_CHECK_INTERVAL_MINUTES` | 세션 점검 주기(분). 30분 단위, 30~360으로 정규화 | `30` |
| `AUTO_MAX_RETRY_PER_LECTURE` | 자동 모드의 강의당 최대 재시도 횟수. 초과 시 pending에서 제외하고 1회 알림. `0`=무제한 | `3` |
| `DOWNLOAD_ENABLED` | 영상 다운로드 사용 여부 | `true` / `false` |
| `DOWNLOAD_DIR` | 다운로드 경로 (비워두면 자동) | `/downloads` |
| `DOWNLOAD_RULE` | 다운로드 규칙 | `mp4` / `mp3` / `both` |
| `AUTO_DOWNLOAD_AFTER_PLAY` | 재생 완료 후 자동 다운로드 | `true` / `false` |
| `STT_ENABLED` | STT 사용 여부 | `true` / `false` |
| `STT_LANGUAGE` | STT 언어 | `ko` / `en` / `` (자동) |
| `WHISPER_MODEL` | faster-whisper 모델 | `tiny` / `base` / `small` / `medium` / `large` |
| `AI_ENABLED` | AI 요약 사용 여부 | `true` / `false` |
| `AI_AGENT` | AI 요약 provider | `gemini` / `openai` / `openrouter` / `ssu` |
| `GEMINI_MODEL` | Gemini 모델 ID | `gemini-3.5-flash-lite` |
| `GOOGLE_API_KEY` | Gemini API 키 (암호화) | — |
| `OPENAI_MODEL` | OpenAI 모델 ID | `gpt-5.6-luna` |
| `OPENAI_API_KEY` | OpenAI API 키 (암호화) | — |
| `OPENROUTER_MODEL` | OpenRouter 모델 ID | `openrouter/auto` |
| `OPENROUTER_API_KEY` | OpenRouter API 키 (암호화) | — |
| `SSU_MODEL` | 숭실대 API Gateway 모델 ID. 등급(추천/고비용/레거시/부적합)은 `summarizer.ssu_model_tier()`가 판정, 부적합은 저장 거부 | `gemini-3.5-flash-lite` |
| `SSU_API_KEY` | 숭실대 API Gateway 키 (암호화, BAZE에서 발급) | — |
| `SUMMARY_PROMPT_EXTRA` | 요약 프롬프트 추가 지시 (기본 형식 뒤에 덧붙음) | — |
| `CHAPEL_SUMMARY_ENABLED` | 채플 과목 요약에 [강연자 소개]/[성경 말씀] 섹션 자동 추가 | `true` / `false` |
| `TELEGRAM_ENABLED` | 텔레그램 알림 사용 여부 | `true` / `false` |
| `TELEGRAM_BOT_TOKEN` | 텔레그램 봇 토큰 (암호화) | — |
| `TELEGRAM_CHAT_ID` | 텔레그램 채팅 ID | — |
| `TELEGRAM_AUTO_DELETE` | 전송 후 파일 자동 삭제 | `true` / `false` |
| `TELEGRAM_NOTIFY_PLAYBACK` | 재생 완료 알림 발송 여부 | `true` / `false` |
| `TELEGRAM_NOTIFY_SUMMARY` | 요약 내용 발송 여부 | `true` / `false` |
| `TELEGRAM_NOTIFY_ERROR` | 오류 발생 알림 발송 여부 | `true` / `false` |
| `TELEGRAM_NOTIFY_DEADLINE` | 마감 임박 알림 발송 여부 | `true` / `false` |
| `TELEGRAM_DEADLINE_THRESHOLDS` | 마감 알림 발송 시점 (마감 전, 시간 단위 CSV) | `168,72,24,12` |
| `AUTO_ENABLED` | 자동 모드 지속 상태 (앱이 관리, LMS 재연결 시 복원용) — `자동 모드 중지` 버튼으로만 `false`가 되며 로그아웃·재시작은 유지 | `true` / `false` |
| `AUTO_SCHEDULE_HOURS` | 자동 모드 스케줄 시각 (CSV, 앱이 관리) | `9,13,18,23` |

## Learning X 기술 메모

| 항목 | 값 |
|------|-----|
| 대시보드 URL | `https://canvas.ssu.ac.kr/` |
| 과목 목록 | `window.ENV.STUDENT_PLANNER_COURSES` (JS 평가) |
| 강의 목록 URL | `https://canvas.ssu.ac.kr/courses/{course_id}/external_tools/71` |
| 강의 목록 iframe | `iframe#tool_content` → `#root` (data-course_name, data-professors) |
| 주차/강의 파싱 | `.xnmb-module-list`, `.xnmb-module_item-outer-wrapper` 등 `.xnmb-*` 클래스 |
| 완료 여부 | `[class*='module_item-completed']` (completed / incomplete) |
| 출석 상태 | `[class*='attendance_status']` (attendance / late / absent / excused) |
| 비디오 | `video.vc-vplay-video1` (1.x) / `video#vp1-video1_html5_api` (2.x, 인트로 `intro.mp4` 선재생) |

## Git 커밋 규칙

형식: `type(scope): 한국어 설명` — 첫 줄 72자 이내

| type | 용도 |
|------|------|
| feat | 새 기능 |
| fix | 버그 수정 |
| refactor | 리팩토링 |
| docs | 문서 |
| test | 테스트 |
| chore | 빌드/도구 설정 |

## 보안 주의사항

아래 항목은 `.gitignore`에 등록되어 있음. 커밋 전 `git status`로 반드시 확인.

- `.secret_key` — 암호화 키. **절대 커밋 금지**
- `db/` — 설정 DB(`app.db`). **절대 커밋 금지** (`db/.gitkeep`만 추적)
- `downloads/` — 다운로드/변환/요약 산출물. **절대 커밋 금지** (`downloads/.gitkeep`만 추적)

**민감 정보 처리**: 학번/비밀번호는 자동 로그인을 방지하기 위해 DB에 저장하지 않고 현재 프로세스 메모리에만 유지한다. API 키와 텔레그램 토큰은 `crypto.py`로 암호화되어 DB에 저장되며 평문으로 저장되지 않는다. 단, 로그인 세션 쿠키(`LMS_SESSION_STATE`)는 백엔드 재시작 후에도 자동 모드가 무인으로 재개될 수 있도록 암호화해 저장한다 — 비밀번호 자체는 아니지만, 탈취 시 재로그인 없이 세션을 하이재킹할 수 있는 새로운 보안 트레이드오프이므로 유출 시 즉시 설정에서 LMS 연결을 해제(쿠키 폐기)하고 다시 연결해야 한다. 대시보드 로그아웃만으로는 쿠키가 지워지지 않는다.
