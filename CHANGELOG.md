# Changelog

버전 형식: `연도.메이저.마이너` (메이저: 새 기능 추가, 마이너: 버그 수정·내부 변경) — v26.7.0부터 적용. 이전에는 `연도.월.버전` 형식이었음.

## [v26.13.1] - 2026-12-14

> v26.13.0은 따로 배포하지 않았으므로 이 버전에 v26.13.0의 변경이 함께 들어 있다.
>
> **기존 사용자 안내**: 업데이트 후 처음 접속하면 로그인 대신 "비밀번호 설정" 화면이 나온다. 정해진 초기
> 비밀번호는 없으며 아래 조건에 맞게 직접 지정한다. 먼저 접속한 사람이 비밀번호를 정하게 되므로 업데이트 직후
> 바로 설정하는 것이 좋다. API 키·텔레그램 설정·요약·로그는 그대로 유지된다. 자동 모드가 켜져 있고 저장된 LMS
> 세션이 유효하면 LMS는 자동으로 다시 연결되고, 그 외에는 **설정 → LMS 계정**에서 한 번 연결해야 한다.
> 자동으로 연결된 경우에는 학번·비밀번호가 메모리에 없어 만료 시 자동 재로그인이 되지 않으므로, 연결을
> 해제한 뒤 다시 연결해 두는 것을 권장한다.

### Added (v26.13.0)

- **대시보드 전용 비밀번호**: LMS 계정 대신 앱 전용 비밀번호로 접속한다. 로그인은 브라우저별로 12시간 유지된다
- **설정에 LMS 계정 항목 추가**: 학번과 LMS 비밀번호로 연결·해제하며, 대시보드에서 로그아웃해도 LMS 연결과
  자동 모드는 유지된다
- **LMS 세션 상태 표시**: 유지 중이면 초록색 `connection`, 연결이 필요하거나 만료됐으면 빨간색 `disconnect`로
  표시하고, 만료 후 자동 재로그인에도 실패하면 텔레그램으로 1회 알린다

### Changed

- **대시보드 비밀번호 조건 강화**: 8자 이상이면서 영문 대문자·소문자·숫자·특수문자를 모두 포함해야 한다.
  비밀번호 설정 화면은 입력할 때마다 조건별로 충족 여부를 빨간색(미충족)·초록색(충족)으로 표시한다. 이미 설정한
  비밀번호는 그대로 쓸 수 있다 (`backend/api/routes/auth.py`, `frontend/js/app.js`)

## [v26.13.0] - 2026-12-14

> **기존 사용자 안내**: 업데이트 후 처음 접속하면 로그인 대신 "비밀번호 설정" 화면이 나온다. 정해진 초기
> 비밀번호는 없으며 8자 이상으로 직접 지정한다. 먼저 접속한 사람이 비밀번호를 정하게 되므로 업데이트 직후
> 바로 설정하는 것이 좋다. API 키·텔레그램 설정·요약·로그는 그대로 유지된다. 자동 모드가 켜져 있고 저장된 LMS
> 세션이 유효하면 LMS는 자동으로 다시 연결되고, 그 외에는 **설정 → LMS 계정**에서 한 번 연결해야 한다.
> 자동으로 연결된 경우에는 학번·비밀번호가 메모리에 없어 만료 시 자동 재로그인이 되지 않으므로, 연결을
> 해제한 뒤 다시 연결해 두는 것을 권장한다.

### Added

- **대시보드 전용 비밀번호**: LMS 계정으로 로그인하던 방식 대신 앱 전용 비밀번호로 접속한다. 최초 접속 시
  지정하고 scrypt 해시만 DB에 저장한다. 로그인은 브라우저별로 유지되며 12시간이 지나거나 백엔드가
  재시작되면 다시 로그인해야 한다. 비밀번호를 잊었을 때의 초기화 방법은 README에 있다
  (`backend/api/routes/auth.py`, `backend/api/auth_dep.py`)
- **설정에 LMS 계정 항목 추가**: 학번과 LMS 비밀번호로 연결·해제한다. 재연결에 실패해도 기존 연결은
  유지된다. 학번과 비밀번호는 기존처럼 메모리에만 두고 DB에 저장하지 않는다 (`backend/api/routes/lms.py`)
- **LMS 세션 상태 표시**: 사이드바와 설정에 세션이 유지 중이면 초록색 `connection`, 연결이 필요하거나
  만료됐으면 빨간색 `disconnect`로 표시한다

### Changed

- **대시보드 로그인과 LMS 연결 분리**: 대시보드에서 로그아웃하거나 로그인이 만료돼도 LMS 연결과 자동 모드는
  유지된다. LMS에 연결하지 않아도 설정·요약·로그는 볼 수 있고, 연결이 필요한 기능은 안내를 표시한다
- **세션 만료 알림 개편**: 세션 점검에서 만료를 발견하고 자동 재로그인에도 실패하면 `disconnect`로 표시하고
  텔레그램으로 1회만 알린다. 회복된 뒤 다시 만료되면 새로 알린다 (`backend/api/session_guard.py`)
- **API 변경**: 기존 `/api/auth/*`의 LMS 로그인은 `/api/lms/connect`·`disconnect`·`status`로 옮겼다. 401은
  대시보드 로그인 필요, 409는 LMS 연결 필요를 뜻한다

## [v26.12.7] - 2026-12-09

### Fixed

- **강의 재생이 "영상이 시작되지 않았습니다."로 실패하던 문제**: 숭실대 commons 동영상 플레이어가 video.js 기반
  UniPlayer 2.0.6으로 바뀌면서 영상 요소가 `video.vc-vplay-video1`에서 `video#vp1-video1_html5_api`로 바뀌었고,
  본 영상 전에 같은 요소로 인트로(`intro.mp4`)를 재생한 뒤 이어보기 다이얼로그를 띄운다. 두 셀렉터를 모두
  인식하고, 인트로에는 1초짜리 가짜 영상을 넣어 바로 넘기며, 인트로 후 뜨는 이어보기 다이얼로그도 처리한다
  (`src/player/background_player.py`)
- **영상 다운로드가 본 강의 대신 인트로를 받을 수 있던 문제**: 다운로드 URL 추출 시 `intro.mp4`/`preloader.mp4`를
  제외한다 (`src/downloader/video_downloader.py`)

## [v26.12.6] - 2026-12-01

### Fixed

- **재생 후 LMS 진도 재확인이 한 번도 값을 읽지 못하던 문제**: Learning X API는 `xn_api_token` 쿠키를
  `Authorization: Bearer` 헤더로 보내야 하는데 헤더 없이 불러 401을 받았다. 진도 조회에 쓰는 강의 번호도
  LTI용 번호를 잘못 골랐고(404), 실제 진도 필드(`attendance_data.progress`)도 찾지 않았다. 세 가지를 모두
  고쳐 로그의 `LMS진도`가 실제 값으로 남는다. 출석 판정은 재스크래핑이 맡고 있어 결과에는 영향이 없었다
  (`src/player/background_player.py`)
- **재생 직후 대시보드 출석 칸이 "-"로 남던 문제**: 재생이 끝나면 완료 상태만 바꾸고 출석 상태는 바꾸지
  않았다. 이제 재검증에서 읽은 LMS 출석 상태를 함께 반영한다 (`backend/api/routes/player.py`)
- **스케줄 회차 사이에 대시보드 목록이 갱신되지 않던 문제**: 과목·강의·과제·퀴즈 목록이 자동 모드 회차에서만
  갱신돼, 그 사이에 제출하거나 시청한 항목이 다음 회차까지 미완료로 보였다. 이제 로그인 세션 주기 점검
  (설정의 점검 주기)마다 목록도 다시 읽는다. 재생 중에는 건너뛰고, 실패하면 기존 목록을 유지한다
  (`backend/api/session_guard.py`)

### Changed

- **자동 모드 회차마다 실행 로그 기록**: 재생할 강의가 없는 회차도 "과목 N개 확인, 재생 대상 N개"를
  백엔드 로그에 남겨 회차가 실제로 돌았는지 확인할 수 있다. 목록 갱신 실패로 회차가 중단되면 경고를
  남긴다 (`backend/api/routes/auto.py`)

## [v26.12.5] - 2026-11-30

### Fixed

- **1시간 이상 영상의 길이가 강의 목록에 표시되지 않던 문제**: LMS는 1시간 미만 영상의 길이를
  `MM:SS`, 1시간 이상은 `HH:MM:SS`로 보여주는데, 앞의 형식만 읽고 있었다. 이제 두 형식을 모두 읽는다.
  표시에만 쓰이는 값이라 재생·출석 처리에는 영향이 없었다 (`src/scraper/course_scraper.py`)

## [v26.12.4] - 2026-11-30

### Fixed

- **amd64 환경에서 업데이트 직후 브라우저 실행이 실패할 수 있던 문제**: 이전 amd64 이미지는
  시스템 Chrome을 쓰느라 `playwright-cache` 볼륨에 Chromium이 없었다. 이번 버전부터 Chromium을
  쓰는데, 이 볼륨이 새 이미지의 브라우저를 가려 실행이 실패했다. 이제 Chromium을 볼륨 밖
  경로(`/opt/ms-playwright`)에 고정 설치해, 예전 compose 파일을 그대로 써도 동작한다
  (`backend/Dockerfile`)

### Changed

- **브라우저를 Playwright 내장 Chromium 하나로 통일**: 시스템 Chrome을 먼저 쓰던 동작을 없애고
  amd64·arm64 모두 같은 Chromium으로 실행한다 (`src/scraper/course_scraper.py`, `backend/Dockerfile`)
- **`playwright-cache` 볼륨 제거**: 브라우저는 이미지에 들어 있어 캐시가 필요 없다. 기존에 만들어진
  볼륨은 더 이상 쓰이지 않으므로 `docker volume rm <프로젝트명>_playwright-cache`로 지워도 된다
  (`docker-compose.yml`)
- **LMS 구조 분석 문서 정정**: 실제 Learning X 페이지와 강의 목록 코드를 대조해 iframe 구조, 완료·D-day
  상태, 로그인 단계, 진도 보고 파라미터 설명을 바로잡았다 (`docs/lms-analysis.md`)

## [v26.12.3] - 2026-11-27

### Fixed

- **같은 과목이 강의 목록 로딩 중 반복적으로 타임아웃되던 문제**: 스케줄 시각(9·13·18·23시)에
  여러 과목을 병렬로 불러오다 일부 과목(글로벌도시이해, 3D그래픽디자인 등)이
  `.xnmb-module-list` 대기 30초를 넘겨 그 사이클에서 통째로 빠지곤 했다. 이제 타임아웃이면
  1회 재시도하고, 그래도 실패할 때만 기존처럼 그 과목을 건너뛰고 에러 로그를 남긴다.
  타임아웃이 아닌 오류는 재시도하지 않는다 (`src/scraper/course_scraper.py`)
- **Gemini 503 "high demand" 오류로 강의 요약이 누락되던 문제**: 서버측 일시 오류(5xx)가 나면
  10초·30초 간격으로 최대 2회 재시도한다. 키 오류·쿼터 초과 같은 4xx는 재시도하지 않는다.
  OpenAI/OpenRouter/숭실대는 OpenAI SDK가 이미 5xx를 자체 재시도하므로 변경 없음
  (`src/summarizer/summarizer.py`)

### Changed

- **테스트 격리**: 테스트가 실제 `db/app.db`와 `logs/`에 작업 이력·로그 파일을 남기던 것을
  `tests/conftest.py`에서 임시 경로로 격리했다. 스크래퍼 에러 로그도 `src/logger.py`와 같은
  로그 경로를 쓰도록 통일했다

## [v26.12.2] - 2026-11-17

### Added

- **숭실대 API 연결 테스트 버튼과 남은 크레딧 막대**: AI 모델을 "숭실대 API Gateway"로 고르면
  설정 화면에 "연결 테스트" 버튼과 남은 크레딧 막대가 나온다. 버튼은 저장된 키로 크레딧
  잔액(`/v1/gateway/credits/`)과 사용 가능 모델 목록을 조회해 "✓ 연결 성공 · 사용 가능 모델
  N개"를 보여주고, 선택한 모델이 목록에 없으면 경고를, 키가 틀리면 "API 키가 올바르지
  않습니다"를 표시한다. 요약 생성 호출이 아니라서 테스트에 크레딧이 들지 않는다. 막대는
  `남은 크레딧 / 할당량 (%)`과 사용량·갱신일을 보여주며 남은 비율이 30% 이하이면 노랑,
  10% 이하이면 빨강으로 바뀐다. 키가 저장돼 있으면 설정 화면을 열 때와 저장할 때 자동으로
  갱신된다 (`backend/api/routes/settings.py`, `src/summarizer/summarizer.py`,
  `frontend/js/settings.js`, `frontend/index.html`)
- 참고: 게이트웨이 사용량 내역상 호출마다 모델 비용과 별도로 개인정보 마스킹
  (`mindlogic-masking`) 비용이 붙는다(확인한 호출에서 모델 0.02, 마스킹 5.0 크레딧)

## [v26.12.1] - 2026-11-17

### Fixed

- **백엔드 재시작 후 자동 모드가 첫 사이클 직후 멈추던 문제**: 재배포·재부팅 뒤 저장된 세션
  쿠키로 자동 모드를 재개하면, 사이클이 끝나고 메모리 정리를 위해 브라우저를 재시작할 때
  쿠키 없이 새 브라우저를 열었다. 쿠키로만 복원된 세션은 학번/비밀번호가 메모리에 없어
  재로그인할 수 없으므로 "브라우저 재시작 실패: 저장된 세션이 만료되었습니다"로 자동 모드가
  꺼지고 다음 스케줄도 실행되지 않았다. 세션은 실제로 유효한 상태였다. 이제 브라우저를 닫기
  직전 세션 쿠키를 보관해 재시작한 브라우저가 이어받는다. 5강의마다 하는 중간 재시작도 같은
  경로라 함께 해결되고, 학번/비밀번호로 로그인한 세션도 재시작 때 불필요한 재로그인을 하지
  않는다. 쿠키가 정말 만료됐으면 이전처럼 재로그인 안내가 나간다 (`src/scraper/course_scraper.py`)

## [v26.12.0] - 2026-11-17

### Added

- **숭실대 API Gateway를 AI 제공자로 추가**: 설정의 AI 모델에서 "숭실대 API Gateway"를 고르고
  BAZE 사이트(좌측 하단 "API Gateway" → "API 키 생성")에서 발급한 키를 넣으면 요약·예상
  문제 생성·채점을 학교 제공 API로 실행한다. OpenAI 호환 엔드포인트
  (`https://factchat-cloud.mindlogic.ai/v1/gateway`)라 기존 OpenAI/OpenRouter와 같은 호출
  경로를 쓴다. 키는 `SSU_API_KEY`로 암호화 저장되고, 사용량은 키 소유자 크레딧에서 차감된다
  (`src/summarizer/summarizer.py`, `src/config.py`, `backend/api/routes/settings.py`)
- **숭실대 API 추천 모델 표시와 부적합 모델 차단**: 키를 저장하면 `/models/?type=llm`으로 실제
  사용 가능 모델을 불러와 ⭐ 추천 → 일반 → 💸 고비용 → ⚠️ 레거시 순으로 보여준다. 추천은
  `gemini-3.5-flash-lite`(기본), `gpt-6-luna`, `claude-haiku-5-5`, `gemini-3.8-flash`,
  `solar-mini4`. 게이트웨이가 가격 정보를 주지 않아 등급은 모델 계열명(opus·fable·pro·sol·max
  등)으로 판정한다. 고비용·레거시·목록에 없는 모델은 저장 전에 확인창을 띄우고, 이미지·영상·
  임베딩·웹검색 전용 등 텍스트 요약에 쓸 수 없는 모델은 저장을 거부한다
  (`frontend/js/settings.js`, `frontend/index.html`)
- **로그인 세션 주기 점검**: 자동 모드가 꺼져 있고 대시보드에도 접속하지 않으면 LMS 세션이
  만료돼도 다음 접속 때에야 알림이 왔다. 이제 백엔드가 설정한 주기(30분~6시간, 기본 30분)마다
  LMS 대시보드에 접속해 세션을 확인한다. 살아 있으면 저장된 세션 쿠키를 갱신하고, 만료됐을 때
  학번/비밀번호가 메모리에 있으면 재로그인하며, 쿠키로만 복원된 세션이면 강제 로그아웃 후
  텔레그램으로 재로그인을 안내한다(`TELEGRAM_NOTIFY_ERROR` 설정을 따름). 설정 탭 재생 섹션에서
  ON/OFF와 시간·분 드롭다운으로 주기를 고른다(`SESSION_CHECK_ENABLED`,
  `SESSION_CHECK_INTERVAL_MINUTES`). 자동 모드가 브라우저를 쓰는 중이면 그 회차는 건너뛰고,
  네트워크 오류는 로그아웃시키지 않는다 (`backend/api/session_guard.py`, `backend/main.py`)

### Changed

- **설정 저장 완료 메시지를 팝업으로 표시**: "설정이 저장되었습니다"가 페이지 맨 위에만 나와
  스크롤을 올려야 보였다. 이제 스크롤 위치와 관계없이 화면 상단 가운데에 3초간 팝업으로 뜬다
  (`frontend/index.html`, `frontend/js/settings.js`)

## [v26.11.6] - 2026-10-21

### Fixed

- **비교과(법정의무교육 등) 과목이 대시보드와 자동 모드에서 빠지던 문제**: 과목 목록은
  가장 많이 등장하는 term(예: `2026년 2학기`)을 현재 학기로 보고 그 학기 과목만 남겼다.
  그런데 비교과·비정규 과목은 학기가 아니라 `비정규과정(2026)`처럼 연도 단위 term을 쓰기
  때문에, LMS에는 있는데 대시보드에 보이지 않았고 자동 재생 대상에서도 빠졌다. 이제 현재
  학기와 같은 연도의 `비정규과정(YYYY)` 과목도 현재 학기로 포함한다. 다른 연도의
  비정규과정과 이전 학기 과목은 지금처럼 제외된다. 비교과 과목의 주차학습 페이지는 정규
  과목과 같은 `external_tools/71`·`.xnmb-*` 구조라 재생과 출석 재검증이 그대로 동작한다.
  실제로 장애인식개선교육 강의 1건을 재생해 `completed`/`attendance` 반영까지 확인했다.
  국문/영문처럼 언어별로 올라온 영상은 서로 다른 항목이고, 한 언어를 봐도 다른 언어는
  출석 처리되지 않으므로 각각 재생 대상이 된다 (`src/scraper/course_scraper.py`)

## [v26.11.5] - 2026-09-29

### Fixed

- **오디오 트랙이 없는 영상이 "mp3 변환 실패" 오류 알림을 보내던 문제**: 고급웹프로그래밍
  5주차 강의영상처럼 비디오 스트림만 있는 mp4는 ffmpeg가 `-vn`으로 비디오를 제외하면 출력
  스트림이 0개가 되어 `Output file #0 does not contain any stream`으로 실패했고, 이 예외가
  그대로 올라와 "자동 모드 오류"가 텔레그램으로 발송됐다. 이제 변환기가
  `NoAudioStreamError`를 던지고, 파이프라인은 mp3 변환/STT/요약만 건너뛴 뒤 오류 없이
  완료 처리한다. mp4는 삭제하지 않고 보존하며(`rule=mp3`이어도 결과 파일 목록에 포함),
  건너뛴 사유는 STT `empty` 상태의 `message`로 로그에 남는다
  (`src/converter/audio_converter.py`, `src/downloader/pipeline.py`)

## [v26.11.4] - 2026-09-28

### Fixed

- **완료 처리할 수 없는 항목(기타 등)이 마감 임박 알림을 계속 보내고, 마감이 있는 미시청
  영상은 알림을 받지 못하던 문제**: 마감 알림은 영상 유형만 제외하고 나머지를 모두 대상으로
  삼았다. 그래서 고급웹프로그래밍 1주차 "기타" 항목처럼 완료 처리할 방법이 없어 계속
  `incomplete`로 남는 항목이, 대시보드의 재생 필요/제출 필요가 0건인데도 마감 168/72/24/12시간
  전 시점마다 텔레그램 알림을 보냈다. 반대로 마감이 있는 미시청 영상은 알림 대상에서 빠져
  있었다. 이제 알림 대상을 대시보드와 같은 기준인 `LectureItem.needs_watch`(미시청 영상)/
  `needs_submission`(미제출 과제·퀴즈)으로 통일해 시청 완료·출석 인정·예정 항목은 제외하고,
  영상은 "영상" 라벨로 알린다. 기타·파일·위키·Zoom·토론은 알림 대상에서 제외된다
  (`src/notifier/deadline_checker.py`)

## [v26.11.3] - 2026-09-25

### Fixed

- **쿠키로만 복원된 세션이 실행 도중 만료되면 로그인된 것처럼 보이는 채로 계속 조용히
  실패하던 문제**: 백엔드 재시작 후 `_resume_auto_from_saved_session()`이 저장된 세션
  쿠키만으로(학번/비밀번호 없이) 자동 모드를 재개하는 경우, 그 시점엔 쿠키가 유효해
  정상 동작한다. 그런데 이후 Learning X 세션이 만료되면 자동 재로그인에 학번/비밀번호가
  필요한데 메모리에 없어 매번 같은 `RuntimeError("자동 재로그인 실패...")`가 반복됐다.
  이 상태에서 `/api/auth/status`는 계속 로그인된 것으로 보여 새로고침은 503, 자동 모드
  시작은 조용히 다음 스케줄까지 잠들어버려(에러만 남고 꺼지지도 않음) 사용자가 원인을
  알 수 없었다. 이제 학번/비밀번호가 없는 세션에서 이 특정 재로그인 실패가 발생하면
  (자격증명이 있는 세션의 재로그인 실패는 SSO 일시 장애일 수 있어 기존처럼 재시도 기회를
  남긴다) 강제로 로그아웃 처리하고(`app_state.scraper = None`) 텔레그램으로 알린 뒤,
  새로고침 요청은 401로 응답한다. 자동 모드도 즉시 꺼지며(다음 로그인 시 재개는 유지),
  스트리밍 중이던 `/ws/status`도 닫혀 프런트가 폴링으로 전환한 뒤 401을 받아 로그인
  화면으로 자동 복귀한다 (`backend/api/session_guard.py`(신규),
  `backend/api/routes/courses.py`, `backend/api/routes/auto.py`,
  `backend/api/routes/ws.py`, `frontend/js/api.js`, `frontend/js/app.js`,
  `src/notifier/telegram_notifier.py`)

## [v26.11.2] - 2026-09-15

### Fixed

- **자동 모드가 백엔드 재시작 후 수동 로그인 전까지는 스케줄대로 동작하지 않던 문제**: 자동
  재생 루프는 로그인으로 생성되는 `app_state.scraper` 프로세스 메모리 싱글턴에 전적으로
  의존한다. 백엔드가 재시작되면(재배포·크래시·호스트 재부팅) 이 싱글턴과 루프가 함께
  사라지고, DB에 `AUTO_ENABLED=true`가 저장돼 있어도 누군가 웹 대시보드에 다시 로그인하기
  전까지는 9/13/18/23시 스케줄이 조용히 아무 일도 하지 않았다(로그 확인 결과 실제로 3일간
  스케줄 미실행). 학번/비밀번호는 여전히 DB에 저장하지 않아 자격증명으로 자동 로그인할 수는
  없으므로, 로그인 성공 시 Playwright 세션 쿠키(storage_state)를 암호화해 저장해두고
  (`Config.save_session_state`/`load_session_state`, DB 키 `LMS_SESSION_STATE`), 백엔드 부팅
  시 `_resume_auto_from_saved_session()`(`backend/main.py`)이 그 쿠키로 로그인 없이 세션을
  복원해 자동 모드를 재개하도록 했다. 쿠키가 이미 만료됐으면(재로그인 불가) 조용히 포기하고
  텔레그램으로만 알린 뒤 기존처럼 수동 로그인을 기다린다(`notify_session_resume_failed`).
  자동 루프가 주기적으로 브라우저를 재시작할 때마다 최신 쿠키로 다시 저장해 SSO 쿠키 로테이션에
  대비하고(`backend/api/routes/auto.py:_snapshot_session`), 명시적 로그아웃 시에는 저장된
  쿠키까지 지워 다음 재개는 반드시 수동 로그인을 거치게 한다
  (`src/scraper/course_scraper.py`, `src/config.py`, `backend/api/routes/auth.py`)

## [v26.11.1] - 2026-09-11

### Fixed

- **로그아웃 후 재로그인 시 자동 모드가 재생 중이던 강의를 즉시 다시 시도하던 문제**:
  `logout()`은 실행 중인 자동 모드 task는 취소하지만 `AUTO_ENABLED` 지속 상태는 끄지
  않는다(의도된 동작 — 재로그인 시 자동 재개하기 위함). 그래서 재로그인할 때마다
  `resume_persisted_auto()`가 자동 모드 사이클을 처음부터 다시 시작했고, 아직 출석
  반영이 확인되지 않은 강의가 매번 pending으로 다시 잡혀 로그인/로그아웃이 반복되면
  같은 강의만 계속 재생 시도하는 것처럼 보였다. 재생 도중 `asyncio.CancelledError`로
  중단되면 새 결과 타입 `RESULT_INTERRUPTED`로 기록하도록 했다 — 억제(재시도 제외)
  카운트에는 반영하지 않되, 5분 쿨다운 동안 해당 강의를 자동 모드 pending에서 제외해
  로그인 직후 즉시 재시도되는 것을 막는다 (`src/playback_ledger.py`,
  `backend/api/routes/auto.py`)

## [v26.11.0] - 2026-09-09

### Added

- **학습 결과 화면에 "전체 STT" 열람 버튼**: 각 주차 항목에 `AI 요약`과 별도로 STT 원문(txt)을
  바로 볼 수 있는 버튼을 추가했다. 요약 시 원본 STT를 삭제한 경우
  (`SUMMARY_DELETE_TEXT_AFTER_SUMMARIZE=true`) 파일이 없으므로 버튼이 비활성 상태로
  표시되고 클릭되지 않는다. STT 원문은 `downloads/text/{과목}/{주차}/{강의}.txt`
  (구버전 CLI는 mp4 옆)에서 탐색하며, 목록 API가 `transcript_available`·`transcript_id`를
  함께 내려준다. 조회/다운로드 엔드포인트 `GET /api/summaries/transcript/{id}`,
  `GET /api/summaries/transcript/{id}/download` 추가 — `.txt`가 아니거나 파일이 없으면 404
  (`backend/api/summary_store.py`, `backend/api/routes/summaries.py`,
  `frontend/js/summaries.js`, `frontend/js/modals.js`)
- **AI 요약 팝업에 "복사" 버튼**: 요약 전문(원본 마크다운)을 클립보드로 복사한다.
  `navigator.clipboard` 우선, 실패 시 임시 `textarea` 폴백. 복사 성공/실패를 아이콘·라벨로
  2초간 피드백 (`frontend/index.html`, `frontend/js/modals.js`)

### Fixed

- **요약 "주요 내용 정리" 번호가 전부 `1.`로 표시되던 문제**: 마크다운 렌더러가 빈 줄이나
  들여쓴 하위 항목(`   - 소주제`)을 만날 때마다 `<ol>`을 닫아, 번호 항목마다 1개짜리
  리스트가 생성되고 브라우저가 모두 `1.`로 렌더링했다. 요약 프롬프트의 형식 예시 자체가
  항목 사이에 하위 불릿·빈 줄을 넣도록 유도해 항상 재현됐다. 렌더러를 들여쓰기별 리스트
  스택 기반으로 재작성해 빈 줄로는 리스트를 닫지 않고, 들여쓴 항목은 중첩 리스트로
  처리하며, 리스트가 아닌 문단·제목이 올 때만 리스트를 닫도록 했다 (`frontend/js/markdown.js`)

## [v26.10.5] - 2026-09-08

### Fixed

- **긴 영상(약 3분 이상)이 출석 처리 안 되던 문제**: Plan A 재생 루프가 fake WebM의 부정확한
  `video.duration` 때문에 실제 길이의 약 85%(마지막 30초 스텝) 지점에서 종료되고, 그 뒤 폴백인
  `_report_completion`은 별도 TargetUrl·`state=3`으로 호출돼 LMS가 `ErrAlreadyInView`로 거부했다.
  결과적으로 LMS 완료 임계값(90%)을 못 넘겨 진도가 반영되지 않았다. 짧은 영상은 우연히 마지막
  스텝이 90%를 넘겨 정상 처리되던 것. 루프 종료 후, 루프에서 이미 `result:true`를 받은 진도
  경로(`lms_url`, `state=8`, page 컨텍스트 fetch)로 `cumulativeTime=실제 duration`(100%)을 한 번
  더 전송하도록 수정 (`src/player/background_player.py`). 실제 duration은 `attendance_items`
  스니핑 값을 우선 사용

## [v26.10.4] - 2026-09-08

### Fixed

- **출석 상태 파싱이 항상 "출석"으로 오판**: `attendance_status` 요소의 class를 부분 문자열로
  검사했는데, 기저 클래스명 `xnmb-module_item-meta_data-attendance_status` 자체에 `"attendance"`가
  포함돼 실제 상태가 `none`(미출석)이어도 `"attendance"`로 읽혔다. 전 과목 96개 강의에서
  `absent`/`late`/`excused`가 한 번도 관측되지 않던 원인. 이 오판 탓에 v26.10.2 재검증이
  false positive를 내고(안 된 재생을 완료 처리), v26.10.3이 미출석 영상을 `needs_watch=False`로
  자동모드에서 제외하는 회귀가 있었다. 공백 분리 토큰 정확 매칭으로 수정하고(`completion`도 동일),
  순수 헬퍼 `_parse_attendance_class`/`_parse_completion_class`로 분리해 테스트를 추가했다
  (`src/scraper/course_scraper.py`)

## [v26.10.3] - 2026-09-08

### Fixed

- **출석은 인정됐으나 `module_item-completed`가 안 된 강의를 자동모드가 반복 재생**: v26.10.2의
  재검증 성공 조건은 `completion=="completed"` 또는 `attendance`가 출석 인정값
  (`attendance`/`late`/`excused`)이면 성공으로 봤지만, 자동모드 재생 대상 판정
  (`LectureItem.needs_watch`)은 `completion=="completed"`만 확인했다. LMS가 출석은 반영했으나
  완료 플래그를 늦게 갱신하는 강의는 검증엔 통과해 억제 원장 행이 삭제되고, 다음 사이클에
  `needs_watch=True`로 다시 pending에 들어와 순수 낭비 재생이 반복됐다. `needs_watch`가 출석
  인정 상태(`attendance`/`late`/`excused`, `absent` 제외)를 완료로 취급하도록 수정하고, 재검증
  성공 판정과 상수(`ATTENDED_STATUSES`)를 공유한다 (`src/scraper/models.py`,
  `src/player/background_player.py`)

## [v26.10.2] - 2026-09-08

### Fixed

- **자동 모드가 이미 재생한 강의를 매 사이클 다시 재생**: 사이클당 실제로 LMS 출석이 반영되는
  강의는 브라우저 세션의 첫 번째 1개뿐이었고, 나머지는 재생·다운로드·STT·AI 요약까지 전부
  수행한 뒤 다음 사이클에 다시 미시청으로 들어와 AI 토큰과 CPU를 강의 수 × 사이클 수만큼
  낭비했다. 원인 2개를 각각 수정한다.
  - **탭 공유(원인 B)**: 자동 루프가 모든 강의를 `app_state.scraper._page` 하나로 재생해
    `add_init_script`와 SPA 잔여 상태가 누적됐다. `CourseScraper.new_page()`/`close_page()`를
    추가하고 강의마다 새 page를 열어 재생한 뒤 폐기한다. 후처리 파이프라인도 재생 page를
    닫은 뒤 전용 page에서 실행한다. 수동 재생과 자동 다운로드에도 같은 격리를 적용
    (`src/scraper/course_scraper.py`, `backend/api/routes/auto.py`, `backend/api/routes/player.py`)
  - **"완료" 정의 불일치(원인 A)**: 스크래핑 `completion`과 재생기 `ended`를 서로 대조하지
    않아 출석 미반영 강의도 완료로 판정했다. 재생 후 강의 목록을 재스크래핑해
    (`CourseScraper.fetch_item_status()`, 3회 시도 · 대기 0/5/15초) `completion`/`attendance`를
    단일 진실 소스로 삼는다. 자동 모드에서 미반영이 확정되면(`verified=False`) 완료 처리도
    후처리 파이프라인(다운로드/STT/요약)도 실행하지 않는다
    (`src/player/background_player.py` — `play_lecture(verify_fn=...)`, `_verify_via_rescrape()`)
- **일시적 재생 오류가 출석 미반영으로 오분류**: 브라우저 크래시·타임아웃·`ErrAlreadyInView`·
  영상 URL 추출 실패가 `attendance_not_recorded`로 기록되고 억제 카운트에도 반영돼, 정상
  강의가 3회 만에 자동 모드에서 제외될 수 있었다. 이제 `verified=False`(재스크래핑으로 확정)만
  억제 대상이고, 일시적 오류는 `play_failed`로 기록하고 카운트하지 않는다.
- **수동 재생이 출석 미반영으로 차단됨**: 사용자가 직접 실행한 재생은 `verified=False`여도
  완료 처리와 자동 다운로드를 진행하고 경고만 표시한다 (파이프라인 차단은 매 사이클 반복하는
  자동 모드 전용). `/api/player/status`에 `warning` 필드 추가.
- **억제 해제 API의 부분 인자 전체 삭제**: `course_id` 없이 `lecture_url`만 넘기면 원장 전체가
  삭제됐다. 이제 `422`로 거부한다.
- **재스크래핑 검증 중 중지가 실패로 처리됨**: 검증 대기 구간의 취소를 재생 본체와 동일하게
  `cancelled`로 처리한다.
- **출석 검증 신호 정리**: `_extract_watched_seconds`가 `viewer_url`의 `endat`을 1순위로 썼는데
  이 값은 우리가 `_report_completion`으로 써넣은 값이라 자기 자신을 검증하는 순환이었다.
  명시적 누적 필드를 1순위로 올리고 `endat`은 폴백으로 강등하며, 사용한 출처를
  `watched_source`로 이벤트 로그에 남긴다. `_confirm_lms_attendance`의 stale 게이트를 제거하고
  진도 API `totalpage` 폴백을 세 경로 모두 `15`(프로덕션 실측값)로 통일하되, `GetTotalPage()`
  라이브값을 얻으면 그것을 우선한다.

### Added

- **반복 실패 강의 재시도 억제 원장**: 출석이 끝내 반영되지 않는 강의를 자동 모드가 무한
  재시도하지 않도록 강의별 시도 이력을 영속 기록한다. `AUTO_MAX_RETRY_PER_LECTURE`회
  반복되면 pending에서 제외하고 텔레그램으로 1회 알린다.
  - `src/playback_ledger.py` 신규, `src/db.py`에 `playback_attempts` 테이블 추가
    (`CREATE TABLE IF NOT EXISTS` — 기존 `db/app.db` 무손상)
  - 재생 성공 시 행을 삭제해 이력을 초기화하고, 검증 불가(`verified=None`)는 `unverified`로
    카운트해 상시화되면 결국 억제되게 한다. 일시적 오류(`error`)는 카운트하지 않는다
  - 알림 중복 방지는 `notified` 컬럼을 실제 가드로 선점(`claim_notification`)하므로 백엔드를
    재시작해도 같은 강의에 대해 두 번 발송되지 않는다
  - `GET`/`DELETE /api/auto/suppressions` + 자동 모드 카드의 "재시도 제외 N개" 배지·모달에서
    개별/전체 해제 (`frontend/js/app.js`, `frontend/js/api.js`)
  - `src/notifier/telegram_notifier.py` — `notify_playback_suppressed()`
- **설정 항목 2개** (설정 > 재생):
  - `PLAYBACK_VERIFY_ENABLED` (기본 `true`) — 끄면 기존 `ended` 판정으로 동작하는 비상 스위치.
    **재검증만** 끈다 — `_extract_watched_seconds` 우선순위와 `total_page` 산출 변경은 되돌리지
    않으므로, 그 롤백은 해당 커밋 revert가 필요하다
  - `AUTO_MAX_RETRY_PER_LECTURE` (기본 `3`) — `0`이면 억제 비활성화(무제한 재시도)

## [v26.10.1] - 2026-09-08

### Fixed

- **음성이 없는 영상에서 "파이프라인 오류: 텍스트 파일이 비어 있습니다" 발생**: 샘플·플레이스홀더
  영상처럼 인식할 음성이 없어 faster-whisper가 세그먼트를 0개 반환하면 빈 STT 텍스트가
  생성되고, 요약 단계에서 `ValueError`로 이어져 자동 모드에 오류가 표시되고 텔레그램
  오류 알림까지 발송됐다. 이제 STT 결과가 비면 하드 에러 대신 요약을 건너뛴다.
  - `src/downloader/pipeline.py` — STT 후 전사본이 비면 빈 txt를 삭제하고
    `stt.status = "empty"`로 표시, 요약 단계 진입하지 않음
  - `backend/api/routes/auto.py` — `stt.status == "empty"`를 오류가 아닌 정보 로그로 처리
  - `backend/api/routes/tasks.py` — 다운로드 task는 `transcribe_empty` 이벤트 로그 기록,
    수동 요약(`summarize-from-file`)은 빈 전사본에 대해 명확한 메시지로 안내
  - 출석(진도 보고)·mp4/mp3 다운로드는 기존과 동일하게 정상 완료

## [v26.10.0] - 2026-09-07

### Added

- **예상 문제 생성·채점 기능**: 시험 범위 주차의 AI 요약본·STT 전사본과 업로드한 강의자료
  (PDF/PPTX/DOCX)를 근거로 예상 문제를 생성하고 풀이·채점한다. AI 기능(`AI_ENABLED`)이
  켜져 있어야 사용 가능하며 별도 설정 항목은 없다 (기존 `AI_AGENT`/키/모델 재사용).
  - `src/quiz/` — 도메인 로직: `materials.py`(문서 텍스트 추출), `material_store.py`(업로드
    파일 저장 `downloads/materials/{course}/{week}/`), `source_collector.py`(주차별 요약+STT+
    자료를 컨텍스트로 병합, 12만자 상한·주차별 균등 트렁케이션), `generator.py`(JSON 스키마
    강제 + 파싱 실패 시 1회 재시도, 큰 컨텍스트는 유형별 분할 호출), `grader.py`(객관식 로컬
    채점, 주관식은 채점기준+답안을 LLM 1회 호출로 채점), `store.py`(SQLite CRUD)
  - `backend/api/routes/quiz.py` — `/api/quiz` (문제셋 생성/목록/조회/삭제), `/api/quiz/materials`
    (업로드/목록/삭제), `/api/quiz/{id}/attempts` (풀이 제출·채점 결과). 생성·주관식 채점은
    `task_manager` 백그라운드 Task(`quiz_generate`/`quiz_grade`)
  - `src/db.py` — `quiz_sets` / `quiz_questions` / `quiz_attempts` 테이블 추가
  - `frontend/` — 사이드바 "예상 문제" 메뉴, 생성 폼(과목·주차 다중선택·자료 업로드·유형별 개수),
    풀이 화면, 채점 결과 화면 (`frontend/js/quiz.js`)
  - `src/summarizer/summarizer.py` — provider 분기를 `generate_text()`로 공개해 요약·문제
    생성·채점이 공유
  - 의존성 추가: `python-multipart`, `pypdf`, `python-pptx`, `python-docx`

## [v26.9.2] - 2026-09-03

### Removed

- **TUI(CUI) 잔재 코드 일괄 제거**: 웹 대시보드 전환이 끝난 뒤에도 실행 경로 없이 남아 있던
  CUI 레이어를 삭제. 각 기능은 이미 `backend/api/routes/*`로 재구현돼 있어 동작 변화 없음.
  - `src/main.py`, `src/ui/` 전체(`auto`·`courses`·`download`·`login`·`player`·`settings`) —
    구 진입점·화면 모듈. `backend`·`tests` 어디서도 import되지 않음
  - `pyproject.toml` — `rich`(CUI 렌더링 전용)·`click`(코드에서 미사용) 런타임 의존성과
    죽은 `[project.scripts]` 엔트리포인트 (`uv.lock` 재생성)
  - `src/config.py` — `Config.save_settings()`·`save_telegram()`·`_save_settings_values()`·
    `has_settings()`·`is_auto_download_after_play_enabled()` (구 TUI 설정 저장 경로. 웹은
    `backend/api/routes/settings.py`가 `db.set_many()`를 직접 호출). 이에 따라 미사용이 된
    `crypto.encrypt` import도 정리
  - `src/downloader/video_downloader.py` — 동기 `download_video()` (파이프라인은 async
    `download_video_with_browser()`만 사용) 및 미사용 import `time`·`IncompleteRead`

### Changed

- **문서를 현재 웹 대시보드 구조에 맞게 최신화**:
  - `README.md`·`CLAUDE.md`의 "프로젝트 구조" 섹션을 실제 `backend/` + `src/` + `frontend/js/`
    구조로 교체 (존재하지 않는 `backend/core`·`frontend/src/pages`·`data/` 경로와 TUI 화면
    나열을 제거)
  - `CLAUDE.md` 제목·설명: `study-helper` / `CUI 환경` → `study-dashboard` / `웹 대시보드`,
    "절대 건드리면 안 되는 것들"·"설계 의도"의 파일 경로를 웹 구조 기준으로 갱신
  - `docs/telegram-setup.md` — 구 TUI 메뉴 안내를 웹 설정 화면 안내로 통일, `data/app.db` → `db/app.db`
  - `README.md` 주의사항의 `data/app.db` → `db/app.db`
  - `frontend/js/settings.js` — 파일 내부에서만 쓰이는 `applyTelegramVisibility`의 불필요한 `export` 제거

### Tests

- 테스트 파일 변경 없음. 삭제한 코드에 연결된 테스트가 없었으며 기존 190개 전부 통과.

## [v26.9.1] - 2026-09-02

### Fixed

- **로그인·자동 모드와 과목 로딩이 경합해 일부 과목 상세가 통째로 유실되던 문제**:
  자동 모드 사이클은 매 실행마다 `fetch_all_details`로 과목 목록을 다시 스크래핑하고,
  사이클 종료·5강의마다 Playwright 브라우저를 재시작(`scraper.close()` → `start()`)한다.
  이 스크래핑/재시작이 `_courses_load_lock`으로 보호되지 않아, 로그인 직후 프론트가 부르는
  `ensure_courses_loaded`(대시보드 통계·마감 체크)나 다른 로그인이 동시에 스크래핑 중일 때
  브라우저가 닫히면 진행 중이던 `fetch_all_details`가 `TargetClosedError`로 끊겨
  해당 과목들의 `CourseDetail`이 `None`이 됐다. 그 결과 미시청 영상·미제출 과제·퀴즈 수가
  실제보다 적게(0으로) 표시됐다.
  - 스크래핑과 브라우저 재시작을 직렬화하는 전역 뮤텍스 `scraper_lock`을 `backend/api/state.py`에
    두고, `ensure_courses_loaded`·`refresh_courses`(기존 `_courses_load_lock` → 별칭),
    자동 모드 사이클의 목록 갱신·중간/사이클 후 브라우저 재시작(`backend/api/routes/auto.py`),
    로그인 시 기존 scraper 교체(`backend/api/routes/auto.py`, `backend/api/routes/auth.py`)가
    모두 이 하나의 락을 잡도록 했다. 재생 자체는 락을 잡지 않는다.

### Tests

- `tests/test_web_auto.py` — 자동 사이클이 `scraper_lock`을 공유하는지, 다른 곳이 락을 쥐면
  사이클 스크래핑이 대기하며 `app_state.details`를 덮어쓰지 않는지 회귀 테스트

## [v26.9.0] - 2026-09-02

### Added

- **텔레그램 알림 종류별 ON/OFF 토글**: 재생 완료 / 요약 발송 / 오류 발생 / 마감 임박 4종을
  설정에서 개별로 켜고 끌 수 있다 (`TELEGRAM_NOTIFY_PLAYBACK`·`TELEGRAM_NOTIFY_SUMMARY`·
  `TELEGRAM_NOTIFY_ERROR`·`TELEGRAM_NOTIFY_DEADLINE`, 기본 모두 켜짐 → 기존 사용자 동작 유지).
  백엔드 전송 지점마다 흩어져 있던 `TELEGRAM_ENABLED + 토큰 + Chat ID` 게이트를
  `Config.should_notify(category)` 하나로 통합 (`src/config.py`,
  `backend/api/routes/{player,tasks,auto,deadline}.py`).
- **마감 임박 알림 발송 시점 설정**: 7일 / 3일 / 1일 / 12시간 / 6시간 전 프리셋 체크박스로
  선택 (`TELEGRAM_DEADLINE_THRESHOLDS`, 시간 단위 CSV, 기본 `168,72,24,12`). 하드코딩돼 있던
  `_THRESHOLDS = [24, 12]`를 `Config.get_deadline_thresholds()`로 대체
  (`src/notifier/deadline_checker.py`).
- 마감 알림 메시지가 48시간 이상 남은 경우 "약 N일 남음"으로 표기 (기존엔 "약 168시간 남음").

### Changed

- 대시보드 마감 목록 표시(`find_approaching_deadlines`)와 텔레그램 전송 시점을 분리.
  표시는 전송 시점 설정과 무관하게 항상 7일 이내 전체를 강의당 1건으로 반환하고, 전송 시점은
  사용자 설정을 따른다. 전송 대상 산출은 `find_deadline_notifications`로 분리
  (`POST /api/deadline/check` 응답 항목에서 `threshold` 필드 제거 — 프론트 미사용).

### Tests

- `tests/test_deadline_checker.py` 신규 — 표시/전송 분리, `parse_deadline_thresholds` 정규화,
  `Config.should_notify` 카테고리 게이트, 이미 알린 항목 스킵
- `tests/test_web_settings.py` — 신규 텔레그램 토글/시점 필드 저장·조회·정규화

## [v26.8.10] - 2026-09-02

### Fixed

- **로그인 직후 자동 마감 체크가 첫 로그인에서 조용히 건너뛰던 문제**: `showApp()`이 설정 로드
  직후 `POST /api/deadline/check`를 호출하는데, 이 시점엔 대시보드 과목 스크래핑(`loadStats`)이
  아직 진행 중이라 백엔드가 409를 반환했고, 프론트가 이를 `.catch`로 삼킨 뒤 `deadlineChecked`를
  `true`로 못박아 그 세션 내내 재시도하지 않았다. 자동 모드를 쓰지 않는 사용자에겐 로그인 시
  마감 알림 기능이 사실상 동작하지 않았다.
  - `deadline.check_deadlines()`가 과목 미로드 시 직접 로드하도록 변경. `get_courses`·`get_stats`에
    중복돼 있던 "없으면 스크래핑" 로직을 `courses.ensure_courses_loaded()` 헬퍼로 추출하고,
    `_courses_load_lock`으로 대시보드 로드와 동시에 실행돼도 스크래핑이 한 번만 일어나도록
    직렬화 (`backend/api/routes/courses.py`, `backend/api/routes/deadline.py`)
  - 프론트: `deadlineChecked`를 호출 성공 시에만 `true`로 설정 → 일시적 503이면 다음 로그인에
    재시도 (`frontend/js/app.js`)

### Removed

- `docs/spec-gap-analysis.md` — study-helper(TUI) 대비 미이식·미구현 기능 목록(2026-06-20 작성).
  11개 항목이 모두 이식·구현 완료되어(1-A~1-D는 2026-06-20, 2-A~2-G는 v26.7.0) 문서의 역할이
  끝났다. 유일하게 실질적으로 남아 있던 2-A(로그인 후 자동 마감 체크 레이스)는 위 Fixed 항목으로
  처리. WebSocket "변경 시에만 push"(2-G)는 단일 사용자 로컬 도구에 불필요하다고 판단해 제외.

### Tests

- `tests/test_web_deadline.py` 신규 — 과목 미로드 시 자체 로드 / 로드된 경우 재스크래핑 안 함 /
  스크래핑 실패 시 503

## [v26.8.9] - 2026-09-01

### Added

- **재생 완료 시 출석 검증 결과를 이벤트 로그에 기록**: 자동 재생이 완료로 처리될 때
  `progress_reported`(진도 API 보고 수락 여부) / `lms_progress_ratio`(재조회한 LMS 저장 진도)를
  `player/play_complete` 이벤트 metadata에 남긴다 (`backend/api/routes/auto.py`). 기존엔
  성공 케이스는 아무 기록도 없어 "출석이 실제로 반영됐는지" 사후 확인이 불가능했다. 이제
  로그 화면·이벤트 로그에서 강의별 반영 여부를 바로 확인할 수 있다.

## [v26.8.8] - 2026-09-01

### Fixed

- **재생은 "완료"인데 LMS는 "미시청"인 문제**: 기존 완료 판정은 재생 시뮬레이션 타이머가
  duration에 도달했는지(`state.ended`)만 봤고, LMS 진도 API가 우리 보고를 실제로 수락했는지와
  완전히 분리돼 있었다. 사전녹화(H.264) 과목은 headless에서 Plan B(진도 API 직접 호출)로
  전환되는데, 이 보고가 `ErrAlreadyInView`·세션 문제로 거부돼도 `ended=True`가 되어
  대시보드 캐시만 "완료"로 바뀌고 LMS엔 반영되지 않았다. (`src/player/background_player.py`)
  - **A안**: 진도 보고 응답(`"result":true`) 수락 여부를 `PlaybackState.progress_reported`로 추적
  - **B안**: 재생 후 `attendance_items` API를 재조회해 LMS에 실제 저장된 진도 비율을 확인
    (`PlaybackState.lms_progress_ratio`). A안·B안이 **둘 다 음성**일 때만 실패로 판정해
    `state.error`를 설정 → 자동 모드/수동 재생이 완료 처리를 하지 않고 다음 사이클에 재시도.
    한쪽만 성공하면 반영 지연으로 보고 완료 유지 (오탐 방지)
  - 자동 모드에서 출석 미반영 발생 시 이벤트 로그(`player/attendance_not_recorded`) 기록 +
    텔레그램 알림 (`backend/api/routes/auto.py`)

### Internal

- 출석 검증 로직 회귀 테스트 12건 추가 (`tests/test_background_player.py` 신규,
  `tests/test_web_auto.py`) — 168/168 통과

## [v26.8.7] - 2026-09-01

### Changed

- **자동 모드는 이제 로그아웃·백엔드 재시작에도 유지된다**: 이전엔 명시적 로그아웃 시
  지속 상태(`AUTO_ENABLED`)를 껐지만, 그러면 세션(로그인)을 계속 유지해야만 자동 모드가
  살아있어 취지에 맞지 않았다. 이제 **`자동 모드 중지` 버튼**으로만 꺼지고, 로그아웃·재시작
  후 재로그인 시 자동으로 재개된다. (학번/비밀번호는 메모리 전용이라 로그아웃 상태에서
  루프를 계속 돌릴 수는 없어, 재로그인 시점에 복원한다.)
  - `backend/api/routes/auth.py`: 로그아웃 시 `AUTO_ENABLED`를 건드리지 않음
  - `backend/api/routes/auto.py`: 재생 취소 경로도 지속 상태를 끄지 않음

### Added

- 자동 모드 복원 동작을 로그로 확인할 수 있도록 `backend.api.routes.auto` /
  `backend.api.routes.auth`에 INFO 로그 추가, 앱 로거를 stdout에 연결
  (`backend/main.py` — `LOG_LEVEL` 환경변수로 조정 가능, 기본 INFO)

### Internal

- 로그아웃 후 재로그인 시 자동 모드 재개 회귀 테스트 추가 (156/156 통과)

## [v26.8.6] - 2026-09-01

### Fixed

- **이미 생성된 AI 요약이 학습 결과·강의 목록에 반영되지 않던 문제**: 다운로드 파이프라인
  재편(v26.7.0) 이후 요약본은 `downloads/summarized/{과목}/{주차}/{제목}_summarized.txt`에
  저장되는데, 요약 조회 로직(`backend/api/summary_store.py`)은 이전 경로
  (`downloads/{과목}/{주차}/...`)와 `db/summaries/`만 확인해 실제 파일을 찾지 못했다.
  - `find_summary_path()`에 파이프라인 실제 저장 경로를 후보로 추가 → 강의 상세에서
    "AI 요약" 버튼을 누르지 않아도 "요약 내용 보기"가 바로 표시됨
  - `list_summaries()`가 `downloads/summarized/` 아래 요약본도 스캔 → 학습 결과 목록에
    자동 표시 (같은 강의가 canonical `.md`와 파이프라인 `.txt` 양쪽에 있으면 `.md` 우선)

### Internal

- 파이프라인 생성 요약본 인식 회귀 테스트 3건 추가 (155/155 통과)

## [v26.8.5] - 2026-09-01

### Fixed

- **웹 설정의 요약 프롬프트가 2줄로 잘려 보이던 문제**: AI 섹션이 숨겨진 상태에서 textarea
  자동 높이 계산이 실행돼 `scrollHeight=0`으로 접히던 버그. `rows`를 12로 늘리고, 높이 계산을
  섹션 표시가 확정된 뒤(`requestAnimationFrame`)로 미루도록 수정 (`frontend/js/settings.js`,
  `frontend/index.html`)
- **채플 과목 요약 섹션이 누락되던 문제**: 감지 조건이 `"비전채플"` 완전일치 부분문자열이라
  `채플`, `비전 채플`(공백), `비전채플Ⅱ`, `Chapel` 등 표기 변형에서 `[강연자 소개]`/`[성경 말씀]`
  섹션이 붙지 않았다. 공백 제거·소문자 정규화 후 `채플`/`chapel` 포함 여부로 감지하도록 개선
  (`src/summarizer/summarizer.py` `is_chapel_course`)

### Added

- **추가 요약 지시사항 입력란** (`SUMMARY_PROMPT_EXTRA`): 웹 설정 화면에 없어 웹 전용
  사용자가 설정할 수 없던 항목을 추가. 빈 값으로 저장해 초기화도 가능
- **채플 과목 자동 섹션 on/off** (`CHAPEL_SUMMARY_ENABLED`, 기본 켜짐): 웹 설정에서 채플
  과목의 강연자·성경 말씀 섹션 자동 추가를 끌 수 있도록 토글 추가. 요약 파이프라인
  전 경로(자동 다운로드/수동 요약/파일에서 요약)에 반영
- 요약 프롬프트가 기본값과 동일하면 빈 값으로 저장해, 이후 기본 프롬프트가 개선되면 자동 반영

### Internal

- 채플 감지·프롬프트 구성·설정 왕복 회귀 테스트 12건 추가 (152/152 통과)

## [v26.8.4] - 2026-09-01

### Fixed

- **자동 모드가 로그아웃/재시작 후 풀리던 문제**: 자동 모드 활성 상태와 스케줄이 프로세스
  메모리에만 있어, 컨테이너/백엔드가 재시작되면 세션과 함께 사라졌다. 이제 활성 상태·스케줄을
  DB(`AUTO_ENABLED`, `AUTO_SCHEDULE_HOURS`)에 저장하고, **백엔드 재시작 후 재로그인 시 자동으로
  재개**한다 (`backend/api/routes/auth.py`, `backend/api/routes/auto.py`, `src/config.py`).
  단, 사용자가 "자동 모드 중지"를 누르거나 명시적으로 로그아웃한 경우에는 지속 상태를 꺼서
  재로그인해도 복원하지 않는다.
- **`.secret_key` 동시 최초 생성 시 빈 키를 읽던 레이스 (CI 테스트 간헐 실패)**: 여러 스레드가
  동시에 키를 처음 생성할 때, 파일이 막 생성됐지만 쓰기 전인 순간 다른 스레드가 읽으면 빈
  바이트(`b''`)를 키로 사용할 수 있었다. `FileExistsError` 경로에만 있던 재시도 읽기를 파일이
  이미 존재하는 경로에도 적용해 해소 (`src/crypto.py`)

### Internal

- 자동 모드 지속·복원, 키 생성 레이스 회귀 테스트 6건 추가 (140/140 통과)

## [v26.8.3] - 2026-09-01

### Fixed

- **로그인 실패 (SSO 사이트 선택 페이지 추가)**: 숭실대가 `canvas.ssu.ac.kr` 로그인 앞단에
  "로그인 할 사이트를 선택해 주세요" 페이지(`xn-sso/customs/canvas-discovery/login.php`)를
  새로 추가하면서, 기존 로그인 자동화가 이 단계를 넘지 못해 `input#userid` 대기 중 타임아웃 →
  로그인 실패(401)가 발생하던 문제 수정 (`src/auth/login.py`) — `perform_login()`에서
  사이트 선택 페이지 감지 시 "숭실대학교"(`a.btn-ssu-main`)를 클릭해 실제 로그인 폼으로
  진입하도록 처리. 이후 통합 로그인(`.login_btn a`) → `smartid.ssu.ac.kr` 단계는 기존과 동일

## [v26.8.2] - 2026-08-31

### Fixed

- **`.secret_key` 경고 로그 도배**: Docker 바인드 마운트로 `.secret_key`가 디렉토리로 생성된 환경에서,
  암호화/복호화가 호출될 때마다 "디렉토리입니다" 경고가 찍혀 설정 저장 1회당 4줄씩 로그가 쌓이던 문제 수정
  (`src/crypto.py`) — 경고는 프로세스당 1회만 출력하도록 변경

### Changed

- **Fernet 키 캐싱**: `encrypt`/`decrypt` 마다 `.secret_key` 파일을 디스크에서 다시 읽던 것을
  경로별 `lru_cache`로 프로세스당 1회만 로드하도록 개선 (`src/crypto.py`)
- **요약 API 요청 타임아웃 명시**: Gemini/OpenAI/OpenRouter 클라이언트에 300초 타임아웃을 지정해,
  응답이 지연되는 provider가 요약 작업 스레드를 무한정 점유하지 못하도록 방지 (`src/summarizer/summarizer.py`)

### Internal

- **`data/` 경로 잔재 정리**: 설정 DB·다운로드 경로가 `db/`·`downloads/`로 전환된 뒤에도 남아 있던
  구버전 `data/app.db`와 빈 `data/` 디렉토리 제거, 관련 문서·주석의 경로 표기 정정
  (`src/db.py` docstring, `backend/Dockerfile`의 `mkdir` 경로, `CLAUDE.md` 프로젝트 구조·보안 주의사항)
- `.gitignore`: 앱이 사용하지 않는 stray `download/`(단수) 디렉토리와 로컬 dev 가상환경(`.venv-*/`) 추가,
  더 이상 존재하지 않는 `data/*` 규칙 제거, `db/.gitkeep`·`downloads/.gitkeep` 추적 시작

### Tests

- `.secret_key` 디렉토리 경고 1회 출력, Fernet 인스턴스 경로별 캐시 재사용 회귀 테스트 추가
- 전체 134/134 통과, Ruff lint/format 통과

---

## [v26.8.1] - 2026-08-13

### Changed

- **AI 요약 모델 카탈로그 최신화**: 2026년 8월 공식 모델 기준으로 Gemini와 OpenAI 선택 목록을 갱신
  - Gemini: 종료된 1.5/2.0 계열을 제거하고 3.6 Flash, 3.5 Flash/Flash-Lite, 3.1 Pro 등을 추가
  - OpenAI: GPT-5.6 Sol/Terra/Luna, GPT-5.5, GPT-5.4 계열 등을 추가
  - 기본 모델을 요약 워크로드에 적합한 `gemini-3.5-flash-lite`, `gpt-5.6-luna`, `openrouter/auto`로 변경
- **모델 선택 UI 개선**: 고정 드롭다운을 검색·직접 입력 가능한 모델 ID 필드로 변경해 신규 모델을 즉시 사용 가능
- **OpenRouter 실시간 카탈로그**: 공식 Models API에서 텍스트 모델 전체를 조회하고, 저장된 API 키가 있으면 계정의 provider 선호·개인정보 정책·가드레일을 반영한 `/models/user` 결과를 사용
- **Gemini 3.x 호환성**: 3.x 모델에서 지원하지 않는 `thinking_budget=0` 설정을 제외해 요약 요청 실패 방지

### Fixed

- OpenRouter에서 실제 사용 가능한 모델이 수백 개임에도 설정 화면에 5개만 노출되던 문제 수정
- OpenRouter Models API 장애 시에도 최신 기본 목록과 직접 입력을 사용할 수 있도록 fallback 추가

### Tests

- 최신 모델 ID, OpenRouter 계정 필터 API, 장애 fallback, 웹 카탈로그 route 회귀 테스트 추가
- 전체 132/132 통과, Ruff lint/format 및 프론트엔드 JavaScript 문법 검사 통과

---

## [v26.8.0] - 2026-08-07

### AI 요약 provider 다중 지원 (Gemini/OpenAI/OpenRouter) · 릴리즈 프로세스 정리

#### 추가

- **AI 요약 provider 확장**: Gemini 전용이던 AI 요약이 OpenAI, OpenRouter API도 지원하도록 확장
  - `src/summarizer/summarizer.py`: `_summarize_openai`/`_summarize_openrouter` 추가 (OpenRouter는 `openai` SDK를 `base_url`만 바꿔 재사용), provider별 모델 목록 상수(`OPENAI_MODEL_IDS`, `OPENROUTER_MODEL_IDS` 등) 추가
  - `src/config.py`: provider별 API 키/모델 저장 필드(`OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `OPENAI_MODEL`, `OPENROUTER_MODEL`) 추가, `Config.get_ai_api_key()`/`get_ai_model()`/`has_ai_credentials()`로 provider 라우팅을 일원화 (기존 `GOOGLE_API_KEY`/`GEMINI_MODEL` 필드는 하위 호환 유지)
  - 설정 화면(웹 대시보드): 기존 "Gemini 모델" 선택을 "AI 모델" provider 드롭다운으로 변경, 선택한 provider에 따라 하위 모델 목록·API 키 입력이 전환되도록 UI 개편 (`frontend/index.html`, `frontend/js/settings.js`)
  - `pyproject.toml`: `openai` 패키지 의존성 추가

#### 변경

- GitHub Release 제목 형식을 `study-dashboard vX.Y.Z` → `vX.Y.Z`로 단순화 (`.github/workflows/release.yml`)
- `README.md`: Gemini 전용 문구를 "AI 요약"으로 일반화, `docs/gemini-api-key.md` 삭제 (provider 다중화에 따라 특정 API 키 발급 가이드 제거)

#### 테스트

- `tests/test_summarizer.py`, `tests/test_config.py`에 provider별 요약 함수·라우팅·AI 활성화 게이팅 테스트 추가 (129/129 통과)

---

## [v26.7.4] - 2026-08-07

### CRITICAL: 로그인 후 모든 페이지에서 "로그인이 필요합니다" 오류

v26.7.2 배포 인프라 개편 시 `docker-compose.yml`의 backend 커맨드를 `--workers 4`로 바꾼 것이
원인이었다. 로그인 상태(`app_state.scraper`)는 프로세스 메모리 싱글턴인데(Redis 등 외부 세션
저장소 없음 — 단일 사용자 로컬 세션 전제로 설계됨), uvicorn `--workers 4`는 독립된 OS 프로세스
4개를 fork한다. 로그인 요청을 처리한 워커의 메모리에만 세션이 저장되고, 이후 요청은 다른 워커로
라우팅될 수 있어 그 프로세스에서는 로그인한 적이 없는 것으로 보여 401이 발생했다.

#### 수정

- `docker-compose.yml`: backend 커맨드에서 `--workers 4` 제거, 단일 프로세스로 고정
  (재발 방지를 위해 절대 워커를 늘리면 안 된다는 주석 추가)
- **`.secret_key` 동시 생성 시 레이스로 빈 키를 읽는 문제**: `os.open(O_CREAT|O_EXCL)`로 파일을
  원자적으로 생성해도 뒤이은 `os.write()`는 별도 단계라, 경쟁에서 진 스레드/프로세스가
  `FileExistsError`를 잡고 곧바로 읽으면 아직 쓰기가 끝나지 않은 빈 파일을 읽을 수 있었음
  (CI에서 `test_concurrent_key_creation_is_consistent` 8-스레드 테스트로 재현·발견).
  쓰기가 끝날 때까지 짧게 재시도하도록 수정 (`src/crypto.py`)

#### 테스트

- `test_crypto.py::test_concurrent_key_creation_is_consistent` 10회 연속 통과로 레이스 해소 확인
- 전체 122/122 통과

---

## [v26.7.3] - 2026-08-07

### GitHub Actions Docker Hub 배포 복구 · 버전 체크 저장소 참조 수정

v26.7.2를 실제로 GitHub Actions를 통해 Docker Hub에 배포하는 과정에서 발견된 배포 인프라 결함 수정.

#### 수정

- **`release.yml`이 v26.7.0 리팩터링 이전 상태로 방치되어 태그 배포가 실패하던 문제**: 루트 `Dockerfile`을
  찾던 것을 `backend/Dockerfile` + `frontend/Dockerfile` 개별 빌드·푸시로 교체, GitHub Release 안내문도
  폐기된 `study-helper` TUI 사용법 대신 실제 dashboard 설치 절차로 교체 (참고: `study-helper` 프로젝트의 배포 방식)
- **`docker-compose.yml` 배포 모드 전환**: 기본값을 Docker Hub 이미지 pull 방식으로 변경
  (`igor0670/study-dashboard-backend`, `igor0670/study-dashboard-frontend`). 로컬 소스 빌드는 주석 처리된
  대안으로 유지
- **버전 체크가 엉뚱한 프로젝트를 참조하던 문제**: `src/updater.py`가 여전히 `igor0670/study-helper`(별개 프로젝트)의
  Docker Hub 태그를 조회하고 있어 "업데이트 있음" 배너가 study-dashboard가 아닌 study-helper의 최신 버전으로
  잘못 표시되던 버그 수정 — `igor0670/study-dashboard-backend`를 조회하도록 교체
- CI `ruff format` 실패 수정 (`src/summarizer/summarizer.py` 긴 라인 줄바꿈)

#### 테스트

- `test_updater.py` 신규 추가 (5건)
- 전체 122/122 통과, ruff lint·format 클린

---

## [v26.7.2] - 2026-08-07

### 코드 리뷰 후속 조치 — 설정 배너 오탐, 보안·안정성 MEDIUM 10건, 프론트/백엔드 생명주기 8건, 코드 정리 LOW 7건

2026-08-06 3-agent 전체 코드 리뷰에서 나온 CRITICAL·HIGH 항목은 v26.7.0/v26.7.1에서 처리했고,
이번 릴리즈는 남은 MEDIUM·LOW 항목을 정리한 버그 수정·내부 정리 릴리즈다.

#### 수정 (놓쳤던 HIGH 1건)

- **설정 미비 배너 permanent false positive**: `GET /api/settings`가 보안상 API 키를 응답에서 제외하는데,
  프론트는 그 값 존재 여부로 배너를 띄워 키가 있어도 항상 "미설정" 경고가 뜨던 문제 수정.
  `HAS_GOOGLE_API_KEY`/`HAS_TELEGRAM_BOT_TOKEN` boolean 필드 추가 (`backend/api/routes/settings.py`, `frontend/js/app.js`)

#### 수정 (보안·안정성 MEDIUM 10건)

- **ffmpeg subprocess timeout 없음**: 손상된 mp4에서 무한 대기하던 문제 — 30분 타임아웃 + `TimeoutExpired` 처리 추가
- **다운로드 파이프라인 부분 실패 시 파일 정보 유실**: mp4/mp3까지 받은 뒤 STT/요약에서 실패하면 이미 완료된 파일 정보가
  통째로 버려지던 문제 — `PipelineStageError`로 부분 결과를 보존해 `task_manager`가 살려서 전달하도록 수정
- **Gemini 빈 응답 시 TypeError**: 안전 필터 차단·`MAX_TOKENS` 시 `response.text`가 `None`이라 의미 없는 에러로 노출되던 문제 — 명확한 `RuntimeError`로 교체
- **요약 프롬프트 템플릿 `str.format` KeyError 위험**: 사용자 편집 프롬프트에 `{text}` 외 중괄호가 섞이면 STT까지 끝낸 뒤 요약이 실패하던 문제 — `str.replace`로 교체
- **로거 FileHandler 미종료로 fd 누적**: 재생/다운로드 실패마다 새 `FileHandler`를 열고 안 닫아 장시간 구동 시 fd 고갈 위험 — `close_error_logger()` 추가
- **`Config.load()`가 매번 DB 스키마 재생성**: 연결마다 `_ensure_schema()`를 실행하던 것을 경로별 캐싱으로 최초 1회만 실행하도록 수정
- **DB 경로가 CWD 의존**: 저장소 루트가 아닌 곳에서 로컬 서버를 띄우면 빈 DB가 새로 생기던 문제 — 절대경로로 고정
- **학번 평문 로깅 불일치**: 로그인 성공 경로만 마스킹이 빠져 있던 것을 실패 경로와 동일하게 `mask_user_id()` 적용
- **`esc()`가 따옴표 미이스케이프**: HTML attribute 컨텍스트에서 fragile하던 XSS 방어를 `&quot;`/`&#39;` 이스케이프 추가로 보강
- **의존성 취약점**: `starlette` 1.0.0→1.4.1, `cryptography` 46.0.5→50.0.0 등 scoped 업그레이드 (major 버전이 걸리는
  `fastapi`/`google-genai`/`rich`/`playwright`는 회귀 위험이 커서 이번 범위에서 제외)

#### 수정 (프론트엔드 UX 4건 · 백엔드 생명주기 4건)

- **검색창 타이핑 중 다운로드 진행 폴링 고아화**: 강의 목록 재렌더링 시 진행 중인 다운로드 row/버튼이 detach되던 문제 —
  `state.activeDownloads`로 추적해 재렌더링 후에도 폴링을 다시 붙이도록 수정
- **두 폴링 루프가 재생 메시지 로그 엘리먼트를 두고 경쟁**: 자동 다운로드 진행률 표시를 별도 엘리먼트(`#player-auto-download-log`)로 분리
- **로그아웃 후 폴링이 안 멈추던 문제**: `showLogin()`이 `state.userId`를 비우도록 수정해 WS `onclose`의 재폴링 재시작을 차단
- **요약 폴링 체인이 로그아웃 시 취소 안 되던 문제**: 재귀 `setTimeout`을 `state.downloadTaskTimers`에 등록해 일괄 취소 가능하도록 수정
- **서버 종료 시 실행 중 task 미취소**: `docker compose down` 중 부분 상태로 방치되던 것을 lifespan 종료 시 일괄 취소하도록 수정
- **로그아웃 시 scraper 정리 중 AttributeError**: 아직 실행 중인 task가 있으면 scraper 정리를 다음 로그인으로 미루도록 수정
- **`stop_play`가 취소 완료 전에 재생 가능 상태로 복귀**: Playwright 정리가 끝나기 전에 재생 재시도가 가능하던 문제 — 중복 대입 제거로 실제 정리 완료를 유일한 신뢰 소스로 삼도록 수정
- **다운로드 Config 매핑 3중 중복·드리프트**: `tasks.py`/`player.py`/`auto.py`에 흩어져 있던 Config→kwargs 매핑을 `run_download_from_config()` 헬퍼로 통합

#### 정리 (코드 품질 LOW 7건)

- 요약 파일 root 경로 계산 캐싱, 레거시 요약 경로 헬퍼 삭제, `_require_auth()` 8개 파일 복붙을 공용 dependency로 통합,
  fragile DOM 참조 정리, 과도하게 넓은 예외 처리 축소, 스트리밍 다운로드 응답 미종료로 인한 소켓 누수 수정,
  재생 취소 신호를 문자열 비교 대신 명시적 플래그로 교체

#### 테스트

- 회귀 테스트 20건 추가 (신규 파일 `test_db.py`, `test_logger.py`, `test_main_lifespan.py`)
- 전체 117/117 통과, ruff lint 클린

---

## [v26.7.1] - 2026-08-06

### CI 회귀 테스트 수정 · HIGH 보안·안정성 항목 10건 수정

#### 수정 (CI 회귀 테스트 5건)

- `test_config.py`: `/downloads` 경로 변경에 맞춰 stale 테스트 값 수정 (2건)
- `test_download_pipeline.py`: `convert_to_mp3`/`transcribe`/`summarize`의 `output_path` 파라미터에 맞춰 fake 함수 시그니처 수정 (2건)
- `tasks.py` `start_download`: `DOWNLOAD_ENABLED` 가드 누락 회귀 복구 — 프론트/auto 다운로드는 여전히 이 설정을 체크하는데 수동 다운로드만 검증이 빠져 있었음

#### 수정 (보안·안정성 HIGH 10건)

- **SSRF 방지**: `lecture_url`을 `canvas.ssu.ac.kr`만 허용하는 검증 추가 (`backend/api/validators.py`)
- **요약 저장 경로 분산 수정**: `start_summarize`/`start_summarize_from_file`이 `summarize()`/`transcribe()`에 `output_path`를 명시 전달하도록 수정
- **영상 다운로드가 이벤트 루프를 블로킹하던 문제 수정**: `_stream_download`를 `run_in_executor`로, `time.sleep`을 `asyncio.sleep`으로 전환
- **Whisper 모델 캐시 레이스 컨디션 수정**: `_model_cache` 접근에 락 추가해 동시 STT 호출 시 KeyError·모델 이중 로딩 방지
- **공유 Playwright page 보호 강화**: 동시 다운로드 가드(`tasks.py`), 수동 재생 시 auto 모드 가드(`player.py`), `refresh_courses` 재생 중 가드 + 락 + 실패 시 기존 상태 보존(`courses.py`)
- **`get_data_path()` 경로 불일치 수정**: `/data` → `/db` — 마감 알림 중복전송 방지 상태가 컨테이너 재시작마다 소실되던 문제 해결
- **`.secret_key` 생성 경쟁·복호화 실패 무음 처리 수정**: `O_CREAT|O_EXCL`로 원자적 생성, 복호화 실패(`InvalidToken`) 시 경고 로그 추가
- **`/ws/status` 인증 체크 추가**: 미인증 연결은 `accept()` 전에 거부(close code 1008)

#### 테스트

- 회귀 테스트 22건 추가 (신규 파일 4개: `test_validators.py`, `test_video_downloader.py`, `test_web_courses.py`, `test_web_ws.py`)
- 전체 104/104 통과

---

## [v26.7.0] - 2026-08-06

### 버전 형식 변경 · 다운로드 파이프라인 재편 · 실시간 상태 스트리밍

#### 변경

- **버전 형식 전환**: `연도.월.버전` → `연도.메이저.마이너`
- **다운로드 디렉터리 구조 재편** (`src/downloader/pipeline.py`)
  - `build_download_paths()`가 `(base_dir, mp4)` 2-tuple 대신 `(base_dir, mp4, mp3, txt, summary)` 5-tuple을 반환하도록 변경
  - `video/`, `audio/`, `text/`, `summarized/` 타입별 하위 디렉터리로 저장 위치를 고정 — 기존엔 `mp4.with_suffix()`로 mp3/txt 경로를 추정해 mp3 단독 다운로드 시 경로가 어긋나는 문제가 있었음
  - `transcribe()`, `summarize()`에 `output_path` 파라미터를 추가해 위 구조에 맞춰 결과물을 저장하도록 함
- **다운로드/DB 저장 경로 변경** (`docker-compose.yml`): `./data` → `./db`, `./download` → `./downloads`

#### 추가

- **실시간 상태 스트리밍**: `GET /ws/status` WebSocket 신설 — 재생·자동모드 상태를 2초 주기로 push, 프론트가 폴링 대신 WebSocket으로 전환 (`backend/api/routes/ws.py`, `frontend/js/app.js`)
- **재생 완료 후 자동 다운로드**: `AUTO_DOWNLOAD_AFTER_PLAY` 설정 시 재생 완료를 트리거로 다운로드 task를 자동 생성 (`backend/api/routes/player.py`)
- **미제출 과제/퀴즈 대시보드**: `GET /api/courses/pending-items` 신설, 통계 카드 클릭 시 모달로 목록 표시
- **STT/요약 파일 다운로드**: `GET /api/tasks/{id}/stt/download`, `GET /api/summaries/{id}/download`
- **강의 검색/필터**: 대시보드 강의 목록에 검색창 + 완료여부 필터 추가
- **설정 미비 배너**: AI 요약 등 미설정 시 대시보드 상단 경고 배너 표시
- 사이드바 메뉴명 변경: "요약 대시보드" → "학습 결과"

#### 수정 (버그·인프라)

- **CRITICAL**: `POST /api/tasks/summarize-from-file`이 디렉터리 재편 이후 5-tuple 언패킹 누락으로 항상 `ValueError` → HTTP 400으로 실패하던 문제 수정 (`backend/api/routes/tasks.py`)
- `CLAUDE.md`: 실행 방법이 존재하지 않는 `study-helper` 서비스를 참조하던 것을 실제 `backend`+`frontend` compose 구성으로, 경로 문서(`data/`→`db/`, `/download`→`/downloads`)를 실제와 일치하도록 수정
- CI: `ruff` lint 대상에 `backend/` 추가, `docker-build` job이 존재하지 않는 루트 `Dockerfile`을 빌드하려던 것을 `backend/Dockerfile`+`frontend/Dockerfile` 개별 빌드로 수정, CI/release 트리거를 `workflow_dispatch` → `push`/`pull_request`/태그 자동 트리거로 복구
- `pyproject.toml`: 패키지명/엔트리포인트를 `study-helper` → `study-dashboard`로 변경(대시보드 정체성 반영), `uv.lock` 재생성
- `.gitignore`: `db/`, `downloads/` 누락 항목 추가 — 암호화된 API 키·평문 학번이 담긴 DB 파일이 커밋될 수 있던 위험 제거

#### 테스트

- `tests/test_web_download.py` — `summarize-from-file` 5-tuple 언패킹 회귀 테스트 추가

---

## [v26.06.1] - 2026-06-20

### study-helper 미이식 기능 이식 (1-A~1-D) · 로컬 개발 환경 지원

#### 추가

- **재생 완료 텔레그램 알림** (`backend/api/routes/player.py`)
  - `_notify_playback_complete()` 헬퍼 추가 — 재생이 정상 종료(`final_state.ended`)됐을 때 텔레그램으로 완료 알림 전송
- **재생 미완료 텔레그램 알림** (`backend/api/routes/player.py`)
  - `_notify_playback_error()`에 `failed: bool = True` 파라미터 추가 — 재생 오류는 `failed=True`, 미완료 종료는 `failed=False`로 구분하여 알림 전송
- **자동 모드 5강의마다 브라우저 재시작** (`backend/api/routes/auto.py`)
  - `_run_auto_cycle()` 루프에 `idx % 5 == 0` 조건 추가 — 5강의 재생마다 `scraper.close()` + `scraper.start()` 호출로 Chromium 메모리 누적 방지 (study-helper 동일 패턴)
- **수동 다운로드 요약 완료 텔레그램 전송** (`backend/api/routes/tasks.py`)
  - `_notify_summary_complete()` 헬퍼 추가 — `start_download()` task 완료 후 요약 파일이 존재하면 텔레그램으로 요약 내용 전송
- **로컬 개발 서버 지원** (`backend/main.py`)
  - `frontend/` 디렉토리가 존재할 때 `StaticFiles`로 마운트 — Docker 없이 `uvicorn backend.main:app --port 8000 --reload` 만으로 프론트+백엔드 동시 구동 가능

#### 테스트

- `tests/test_web_player.py` — 재생 완료·오류·미완료 텔레그램 알림 3건 추가 (RED→GREEN)
- `tests/test_web_auto.py` — 자동 모드 5강의 주기 브라우저 재시작 검증 신규 파일
- `tests/test_web_download.py` — 수동 다운로드 요약 완료 텔레그램 전송 검증 추가
- 전체 81/81 통과

---

## [v26.05.1] - 2026-05-20

### study-helper 원본 대비 미마이그레이션·미완성 기능 완성

#### 수정 (안정성·퇴보 복구)

- **`_send_document` 검증 로직 복구** (`src/notifier/telegram_notifier.py`)
  - 파일 존재 여부 확인, 50 MB 크기 제한, HTTP/API 오류 상세 로깅(`_err`) 재추가 — 대시보드 이식 과정에서 누락된 study-helper 원본 로직 복원
- **자동 모드 브라우저 재시작 추가** (`backend/api/routes/auto.py`)
  - `_auto_loop()` 각 사이클 완료 후 `scraper.close()` + `scraper.start()` 호출 — 장시간 자동 재생 시 Chromium 메모리 누적 방지

#### 추가

- **자동 모드 미설정 기능 소프트 경고** (`backend/api/routes/auto.py`, `frontend/index.html`, `frontend/js/app.js`)
  - `POST /api/auto/start` 응답에 `warnings[]` 추가 — 다운로드 자동화·STT·AI 요약·텔레그램 미설정 시 항목별 경고 메시지 포함
  - 프론트엔드 자동 모드 카드에 `#auto-warnings` 배너 추가 — 경고 ON 시 amber 텍스트로 표시, OFF 시 초기화
- **수동 재생 실패 텔레그램 알림** (`backend/api/routes/player.py`)
  - `_notify_playback_error()` 헬퍼 추가 — 재생 오류(`final_state.error`)와 예외(`except Exception`) 두 경로 모두에서 텔레그램 알림 전송
- **과거 학기 요약 탐색 구현** (`frontend/js/app.js`)
  - `loadSummaryTerm()`을 async 함수로 교체 — `GET /api/summaries` 호출 후 선택 학기 필터링, 과목별 그룹 카드 렌더링, 각 요약 클릭 시 요약 팝업 연결
- **버전 체크 API 및 프론트엔드 업데이트 배지** (`backend/main.py`, `frontend/index.html`, `frontend/js/app.js`)
  - `GET /api/version` 엔드포인트 추가 — Docker Hub 최신 태그를 비동기 조회하여 업데이트 가능 여부 반환
  - 로그인 후 버전 조회 자동 실행 — 사이드바 하단에 현재 버전 표시, 업데이트 가능 시 amber 배지 표시

---

## [v26.04.13] - 2026-04-16

### P0/P1 안정성 개선 · 로깅 강화 · 문서 최신화

#### 수정 (버그·안정성)

- **`courses.py` Race condition 제거** (`backend/api/routes/courses.py`)
  - `get_courses()` 엔드포인트에 `_courses_load_lock` 적용 — 동시 요청 시 `fetch_courses()` 중복 실행 방지
  - 강의 목록 로드 실패 시 `503` HTTP 에러로 명확한 응답 반환
- **`crypto.py` 키 경로 로직 통합** (`src/crypto.py`)
  - `_load_or_create_key()`의 인라인 중복 경로 계산을 `_resolve_key_path()` 호출로 통합
  - `.secret_key`가 디렉토리인 경우(Docker 볼륨 마운트) `logger.warning`으로 경고 출력
  - `decrypt()`의 `except (InvalidToken, Exception)` → `InvalidToken`과 일반 `Exception` 분리 처리 — 예상 밖 오류는 `logger.warning` 기록
- **`backend/main.py` 초기화 오류 명확화** (`backend/main.py`)
  - `db.init()` / `Config.load()` 실패 시 `logger.critical` + `RuntimeError` 발생 — 기존 traceback 크래시 → 즉시 원인 파악 가능

#### 개선 (로깅·가시성)

- **`background_player.py` 무음 예외 개선** (`src/player/background_player.py`)
  - networkidle 대기 실패 / Plan A·B commons meta duration 조회 실패 시 `except Exception: pass` → `log(...)` 호출로 교체 (3곳)
- **`video_downloader.py` 프레임 평가 오류 로깅** (`src/downloader/video_downloader.py`)
  - 주석 처리된 디버그 코드 제거, `except Exception: pass` → `logger.debug("frame 평가 오류: %s", e)`로 교체
  - `logging` 모듈 및 `logger` 추가
- **자동 다운로드 완료 파일명 표시** (`frontend/js/app.js`)
  - 재생 후 자동 다운로드 완료 메시지가 파일 타입(`mp4, mp3`)만 표시하던 것을 실제 파일명(`완료: 파일명.mp4`)으로 변경 — 일반 다운로드 완료 표시와 일관성 확보

#### 문서

- **`docs/lms-analysis.md` 최신화** — 3개 섹션 갱신
  - 인증(섹션 2): `expect_navigation` 방식 → 폴링 기반 판정 흐름, JS 다이얼로그 처리, `ensure_logged_in()` 진입점 설명 추가
  - 백그라운드 재생(섹션 5): "ARM64 전용" → "항상 적용"으로 H.264 우회 설명 수정, 사전 처리 라우트/리스너 표(`_sniff_attendance_duration`, `_fix_commons_endat`, `_block_flash_global`) 추가, ErrAlreadyInView 우회 2단계 → 3단계로 갱신
  - 브라우저 설정(섹션 7): 신규 인수 8개 추가(`--disable-web-security`, `--use-fake-ui-for-media-stream`, `--window-size`, `--js-flags`, `--aggressive-cache-discard`, `--renderer-process-limit=2` 등)
- **`docs/web-completeness-checklist.md` 삭제** — 구현 완료로 불필요

---

## [v26.04.12] - 2026-04-15

### P2-A: 텔레그램 테스트, 마감 알림, Task 영속화 + 프론트엔드 모듈 분리

#### 추가
- **텔레그램 연결 테스트** (`backend/api/routes/settings.py`, `frontend/index.html`, `frontend/js/app.js`)
  - `POST /api/settings/telegram/test` 엔드포인트 — 봇 토큰·Chat ID 유효성 검증 후 테스트 메시지 전송
  - 텔레그램 설정 섹션에 "연결 테스트" 버튼 추가 — 성공/실패 결과 인라인 표시
- **마감 임박 알림 웹 연결** (`backend/api/routes/deadline.py`, `backend/main.py`, `backend/api/routes/auto.py`, `frontend/index.html`, `frontend/js/app.js`)
  - `POST /api/deadline/check` 엔드포인트 — 미완료 과제·퀴즈 중 마감 임박 항목 조회, 텔레그램 설정 시 알림 자동 전송
  - 강의 목록 페이지 우상단 "마감 확인" 버튼 — 임박 항목 목록 및 전송 결과 alert 표시
  - 자동 모드 사이클 시작 시 강의 목록 갱신 직후 마감 임박 체크 자동 실행
- **Task SQLite 영속화 + 오래된 Task 정리** (`src/db.py`, `backend/api/task_manager.py`, `backend/main.py`)
  - `tasks` 테이블 스키마 추가 (`src/db.py`) — id, kind, status, stage, result, metadata 등 전체 상태 저장
  - `persist_task()` / `load_tasks()` / `purge_old_tasks()` 헬퍼 함수 추가
  - 완료·실패·취소 task를 DB에 자동 저장, 앱 시작 시 7일치 이력 복원, 만료 task 자동 정리
- **단독 AI 요약 실행** (`backend/api/routes/tasks.py`, `frontend/js/app.js`)
  - `POST /api/tasks/{task_id}/summarize` — STT 완료 task에서 별도 요약 task 생성
  - 다운로드 완료 후 STT가 있으면 "요약 실행" 버튼 동적 추가, 완료 시 "요약 보기"로 전환
- **자동 모드 스케줄 실시간 업데이트** (`backend/api/routes/auto.py`, `frontend/js/app.js`)
  - `PUT /api/auto/schedule` 엔드포인트 — 자동 모드 재시작 없이 스케줄 시간 변경
  - 스케줄 모달 적용 시 실행 중이면 stop+start 대신 PUT 호출

#### 개선
- **프론트엔드 JS 모듈 분리** (`frontend/js/`)
  - `app.js` 60.7KB → 38.9KB (990줄)으로 축소
  - `modals.js` — STT·요약 모달 (93줄)
  - `logs.js` — 로그 조회·렌더링 (172줄)
  - `settings.js` — 설정 폼·`applySettingsVisibility`·`loadAppSettings` (184줄)
  - `summaries.js` — 요약 대시보드 (129줄)
- **README 기술 스택 현행화** (`README.md`)
  - Frontend 뱃지를 React/TypeScript/Vite → HTML5/JavaScript/Tailwind CSS로 교체

---

## [v26.04.11] - 2026-04-15

### 요약 대시보드, STT 웹 통합, 로그인 안정성 개선

#### 추가
- **요약 대시보드** (`frontend/index.html`, `frontend/js/app.js`, `backend/api/routes/summaries.py`, `backend/api/summary_store.py`)
  - 사이드바에 **요약 대시보드** 메뉴 항목 추가
  - `GET /api/summaries` 엔드포인트 — `data/summaries/{term}/{course}/{week}/{title}.md` 구조를 재귀 스캔해 메타데이터 목록 반환
  - `list_summaries()` 헬퍼 함수 (`summary_store.py`)
  - 과목별 필터 칩 + 과목→주차 그룹화 카드 목록 UI
  - 카드 클릭 시 기존 요약 팝업 모달 연결
  - 요약이 없을 때 빈 상태 안내 표시
- **STT 텍스트 조회 API** (`backend/api/routes/tasks.py`)
  - `GET /api/tasks/{task_id}/stt` — 다운로드 태스크의 STT 결과 텍스트 파일 내용 반환
  - 다운로드 완료 시 프론트엔드에서 "STT 보기" 버튼 동적 추가 및 모달 연결
- **Whisper 모델 로딩 단계 세분화** (`src/downloader/pipeline.py`, `src/stt/transcriber.py`)
  - STT 단계를 `stt_loading`(모델 로딩 중) → `transcribing`(변환 중)으로 분리
  - `on_model_loaded` 콜백 추가로 웹 UI에 로딩 상태 실시간 반영

#### 수정
- **로그인 감지 로직 개선** (`src/auth/login.py`, `src/scraper/course_scraper.py`)
  - `"login" in page.url` 단순 URL 체크 → `_needs_login()` 함수로 교체
  - Canvas가 미인증 사용자를 `/login` 없는 URL(예: `/?`)로 리다이렉트하는 경우에도 `.login_btn` 버튼 존재 여부로 정확히 감지
  - `ensure_logged_in()`, `fetch_courses()`, 세션 만료 감지 등 4개 호출부 일괄 적용
- **`player.py` 서버 기동 오류 수정** (`backend/api/routes/player.py`)
  - 존재하지 않는 `get_current_user`를 `src.config`에서 임포트하는 중복 코드 블록 제거
  - `router = APIRouter()` 재선언으로 인한 라우터 덮어쓰기 문제 해결
  - `/status` 엔드포인트 복원

---

## [v26.04.10] - 2026-04-14

### 요약 팝업 모달, P0 보안/안정성 개선 (통계 자동 로딩·CORS·player status)

#### 추가
- **요약 내용 팝업 모달** (`frontend/index.html`, `frontend/js/app.js`)
  - 강의 row의 `요약 내용 보기` 버튼 클릭 시 전체 페이지 이동 대신 오버레이 팝업 표시
  - backdrop blur, X 버튼, backdrop 클릭, ESC 키로 닫기 지원
  - 모달 열리는 동안 body 스크롤 잠금, 닫힐 때 복원
  - `GET /api/summaries/{summary_id}` 호출 → `renderMarkdown()`으로 안전한 마크다운 렌더링
  - 강의명·과목·주차 메타 정보 헤더 표시, 스크롤 가능한 본문 영역
- **통계 오류 배너** (`frontend/index.html`)
  - `#stats-error` 영역 추가 — 통계 로딩 실패 시 에러 메시지 표시

#### 변경
- **`GET /api/courses/stats` 자동 로딩** (`backend/api/routes/courses.py`)
  - `app_state.details`가 비어있을 때 asyncio Lock 획득 후 과목·강의 정보 자동 로딩 (double-check 패턴)
  - 동시 요청 시 중복 로딩 방지
  - LMS 로딩 실패 시 503 + 사용자 친화적 에러 메시지 반환
  - 응답에 `"loaded": true` 필드 추가
  - 프론트의 취약한 `total_videos === 0` 임시 workaround 제거 (백엔드 자동 로딩으로 대체)
- **통계 로딩 spinner/skeleton** (`frontend/js/app.js`)
  - `loadStats()` 호출 즉시 세 통계 카드에 spinner 표시
  - 성공 시 숫자로 교체, 에러 배너 자동 숨김
  - 실패 시 `—` 표시 + `#stats-error` 배너에 에러 메시지 노출
- **CORS 정책 강화** (`backend/main.py`)
  - `allow_origins=["*"]` 제거
  - `CORS_ALLOWED_ORIGINS` 환경변수로 허용 origin 지정 가능 (콤마 구분)
  - 기본값: `http://localhost`, `http://localhost:80`, `http://localhost:443`, `http://127.0.0.1`
  - `allow_credentials=True` 추가
- **`GET /api/player/status` 인증 정책 결정** (`backend/api/routes/player.py`)
  - 로컬 단일 사용자 서비스 + 재생 상태 polling 용도로 인증 불필요 결정
  - 외부 노출 환경에서는 `_require_auth()` 추가 필요함을 주석으로 명시
- **Gemini 모델 설정 드롭다운 전환** (`frontend/index.html`, `frontend/js/app.js`)
  - AI 에이전트 선택 UI 제거 (Gemini 단일 엔진 통합)
  - 모델 텍스트 입력 → 드롭다운 선택으로 변경 (`gemini-2.5-flash` 기본값)
- **요약 프롬프트 textarea 자동 높이** (`frontend/index.html`, `frontend/js/app.js`)
  - 고정 `rows="12"` 제거 → `autoResizeTextarea()` 기반 내용에 맞는 자동 확장

---

## [v26.04.09] - 2026-04-14

### STT 다운로드 파이프라인, AI 요약 파이프라인, 프롬프트 편집 UI, 설정 화면 개선

#### 추가
- **다운로드 → STT 변환 파이프라인 연결** (`src/downloader/pipeline.py`, `backend/api/routes/tasks.py`, `src/config.py`)
  - `download_lecture_media()`에 STT 파라미터 추가: `stt_enabled`, `stt_model`, `stt_language`, `delete_audio_after_stt`
  - 다운로드 완료 후 Whisper STT 변환 step 자동 실행 (mp3 / both 규칙에서만 활성)
  - STT 변환 성공 시 `.txt` 파일을 task result에 포함
  - `delete_audio_after_stt` 옵션 활성화 시 변환 완료 후 mp3 파일 자동 삭제
  - 웹 다운로드 task에서 `Config.STT_ENABLED`, `Config.WHISPER_MODEL`, `Config.STT_LANGUAGE`, `Config.STT_DELETE_AUDIO_AFTER_TRANSCRIBE` 반영
  - STT 성공/실패 행위 로그 (`event_type="stt"`) 기록
- **다운로드 → STT → AI 요약 파이프라인 연결** (`src/downloader/pipeline.py`, `backend/api/routes/tasks.py`, `src/summarizer/summarizer.py`)
  - `download_lecture_media()`에 요약 파라미터 추가: `ai_enabled`, `ai_agent`, `ai_api_key`, `ai_model`, `summary_prompt_template`, `summary_prompt_extra`, `delete_text_after_summary`
  - STT 변환 성공 후 Gemini 요약 step 자동 실행
  - 요약 성공 시 `_summarized.txt` 파일을 task result에 포함
  - `delete_text_after_summary` 옵션 활성화 시 요약 완료 후 STT 원본 txt 파일 자동 삭제
  - 웹 다운로드 task에서 `Config.AI_ENABLED`, `Config.AI_AGENT`, `Config.GOOGLE_API_KEY`, `Config.GEMINI_MODEL`, `Config.get_summary_prompt_template()`, `Config.SUMMARY_PROMPT_EXTRA`, `Config.SUMMARY_DELETE_TEXT_AFTER_SUMMARIZE` 반영
  - AI 요약 성공/실패 행위 로그 (`event_type="summary"`) 기록
- **AI 요약 프롬프트 편집 UI** (`frontend/index.html`, `frontend/js/app.js`, `frontend/js/state.js`, `backend/api/routes/settings.py`, `src/config.py`)
  - 웹 설정 화면 AI 요약 섹션에 프롬프트 textarea 추가
  - 편집 버튼으로 readOnly 토글, 편집 완료 후 저장 가능
  - 초기화 버튼으로 `DEFAULT_SUMMARY_PROMPT`로 즉시 복원
  - `SUMMARY_PROMPT_TEMPLATE` 설정으로 저장, `{text}` placeholder에 STT 원문 삽입 지원
  - `GET /api/settings`에 `SUMMARY_PROMPT_TEMPLATE`, `SUMMARY_PROMPT_DEFAULT` 추가
  - `PUT /api/settings`에서 `SUMMARY_PROMPT_TEMPLATE`, `SUMMARY_DELETE_TEXT_AFTER_SUMMARIZE` 처리
- **비전채플 과목 전용 요약 프롬프트 추가** (`src/summarizer/summarizer.py`)
  - 과목명에 "비전채플" 포함 시 `[강연자 소개]`, `[성경 말씀]` 섹션 자동 추가
- **웹 설정 STT 삭제 토글 추가** (`frontend/index.html`, `frontend/js/app.js`)
  - `STT 변환 후 mp3 삭제` 토글: STT 활성 시에만 활성화
  - `AI 요약 후 원본 txt 삭제` 토글: AI 요약 활성 시에만 활성화
  - 다운로드 규칙이 `mp4`이면 STT 섹션 숨김, STT 비활성이면 AI 요약 섹션 숨김
- **로그 조회 메뉴에 AI 요약 필터 추가** (`frontend/index.html`, `frontend/js/app.js`)
  - 사이드바 로그 드롭다운에 `AI 요약` 유형 필터 추가
- **설정 화면 테스트** (`tests/test_web_settings.py`, `tests/test_web_download.py`, `tests/test_config.py`, `tests/test_summarizer.py`, `tests/test_download_pipeline.py`)
  - 다운로드 규칙/STT/AI 설정 저장 및 자동 비활성화 로직 테스트 추가
  - `DOWNLOAD_DIR` DB 무시 정책 테스트 추가
  - 요약 프롬프트 빌드 로직 및 chapel 추가 섹션 테스트 추가
  - 웹 다운로드 task STT/AI 파라미터 전달 테스트 추가

#### 변경
- **Gemini 모델 설정을 텍스트 입력에서 드롭다운 선택으로 변경** (`frontend/index.html`, `frontend/js/app.js`)
  - `gemini-2.5-flash` (무료 티어 지원, 권장), `gemini-2.0-flash`, `gemini-1.5-flash`, `gemini-1.5-pro` 선택 지원
  - DB에 모델 미설정 시 `gemini-2.5-flash` 자동 기본 선택
- **AI 에이전트 선택 UI 제거** (`frontend/index.html`)
  - Gemini 단일 엔진으로 통합됨에 따라 에이전트 선택 드롭다운 제거
- **요약 프롬프트 textarea 자동 높이 조정** (`frontend/index.html`, `frontend/js/app.js`)
  - `rows="12"` 고정 → `autoResizeTextarea()` 기반 내용에 맞는 자동 확장으로 변경
  - 설정 로드·초기화·편집 중 타이핑 시 실시간 높이 반영

---

## [v26.04.08] - 2026-04-14

### 대시보드 재구성, 다운로드 경로 고정, DB 행위 로그 및 로그 조회 UI

#### 추가
- **대시보드 미처리 항목 통계** (`src/scraper/models.py`, `backend/api/routes/courses.py`, `frontend/index.html`, `frontend/js/app.js`)
  - 과제/퀴즈 제출 필요 여부를 집계하는 `needs_submission`, `pending_assignment_count`, `pending_quiz_count` 추가
  - `/api/courses`, `/api/courses/stats`, 강의 상세 주차 payload에 미시청 영상/과제/퀴즈 카운트 추가
  - 메인 대시보드에 `미시청 영상`, `제출 필요 과제`, `제출 필요 퀴즈` 카드 표시
  - 강의 목록 과목 카드에 `미시청 영상 n개 / 과제 n개 / 퀴즈 n개` 형식의 요약 표시
- **DB 기반 행위 로그 저장소** (`src/db.py`, `src/event_log.py`)
  - `event_logs` SQLite 테이블 추가
  - 모든 로그에 `YYYY-MM-DD HH:mm:ss` 형식의 `created_at` 타임스탬프 저장
  - `password`, `token`, `api_key`, `secret`, `cookie`, `authorization` 등 민감 키워드 metadata 자동 마스킹
  - 로그인 실패 시 사용자 ID 일부 마스킹 지원
  - 로그 저장 실패가 본 기능을 막지 않도록 best-effort `record_event()` 구현
- **행위 로그 기록 연결** (`backend/api/routes/auth.py`, `backend/api/routes/settings.py`, `backend/api/routes/player.py`, `backend/api/routes/tasks.py`)
  - 로그인 성공/실패, 로그아웃 기록
  - 설정 변경 성공/실패 및 변경 전후 snapshot 기록 (민감값 마스킹)
  - 영상 재생 시작/완료/실패/중지/중지 요청 기록
  - 다운로드 시작/완료/실패/미지원/취소 요청 기록
- **행위 로그 조회 API/UI** (`backend/api/routes/logs.py`, `backend/main.py`, `frontend/index.html`, `frontend/js/app.js`, `frontend/js/state.js`)
  - `GET /api/logs` 추가: `event_type`, `status`, `limit` 필터 지원
  - 좌측 사이드바에 “로그 조회” 드롭다운 추가
  - `전체 로그`, `로그인/로그아웃`, `설정 변경`, `영상 재생`, `다운로드` 유형별 조회 메뉴 추가
  - 로그 조회 페이지에서 시간, 구분, 상태, 대상, 메시지/오류, 사용자 표시
  - 로그 새로고침 버튼 및 상태별 배지 UI 추가

#### 변경
- **대시보드/강의 목록 표시 정책** (`frontend/index.html`, `frontend/js/app.js`)
  - 메인 대시보드의 기존 `전체 강의 완료 / 전체` 카드 제거
  - 강의 목록 과목 카드의 진행률 텍스트/막대 제거
  - 과목별 미처리 항목 유무에 따라 `진행 필요` / `완료` 상태 표시
- **다운로드 경로 고정** (`src/config.py`, `backend/api/routes/settings.py`, `src/ui/settings.py`, `frontend/index.html`, `frontend/js/state.js`, `docker-compose.yml`)
  - 웹/CLI 설정 화면에서 다운로드 경로 입력 기능 제거
  - `Config.get_download_dir()`가 항상 컨테이너 내부 `/download`를 반환하도록 고정
  - 기존 DB에 저장된 `DOWNLOAD_DIR` 값은 무시
  - `docker-compose.yml`에서 저장소 `./download`를 컨테이너 `/download`로 마운트하도록 명시
  - README의 `DOWNLOAD_HOST_DIR` override 안내 제거 및 `/download` 고정 정책 반영
- **체크리스트 갱신** (`docs/web-completeness-checklist.md`)
  - 대시보드/다운로드 경로 변경 완료 항목 추가
  - DB 행위 로그 및 로그 조회 UI 완료 항목 추가
  - 남은 구현 필요 항목을 최신 상태로 재정리
- **포맷 정리**
  - 전 저장소 `ruff format --check .` 통과를 위해 기존 미포맷 파일 정리

#### 테스트
- **`tests/test_models.py`**
  - 과제/퀴즈 제출 필요 카운트 및 upcoming/completed 제외 검증
- **`tests/test_config.py`**
  - 다운로드 경로 `/download` 고정 및 저장된 과거 `DOWNLOAD_DIR` 무시 검증
- **`tests/test_web_summaries.py`**
  - `/api/courses`, `/api/courses/stats`의 미시청 영상/과제/퀴즈 카운트 payload 검증
- **`tests/test_web_settings.py`**
  - 설정 변경 로그 저장 및 민감값 마스킹 검증
- **`tests/test_event_log.py`**
  - 타임스탬프 형식, 민감 metadata 마스킹, 로그 저장 실패 격리, 사용자 ID 마스킹 검증
- **`tests/test_web_logs.py`**
  - 로그 조회 API 인증 요구 및 event_type/status 필터 검증
- **`tests/test_web_auth.py`**, **`tests/test_web_player.py`**, **`tests/test_web_download.py`**
  - 로그인/로그아웃, 재생, 다운로드 행위 로그 기록 검증

#### 검증
- `uv run ruff format --check .` — 64 files already formatted
- `uv run ruff check .` — All checks passed
- `node --check frontend/js/app.js` — 통과
- `node --check frontend/js/state.js` — 통과
- `uv run pytest` — 62 passed
- `uv run python -m compileall -q backend src tests` — 통과
- `docker compose config` — 통과

## [v26.04.07] - 2026-04-14

### Background Task 공통화 및 프론트 모듈 분리

#### 추가
- **공통 백그라운드 태스크 관리자** (`backend/api/task_manager.py`)
  - `ManagedTask` 상태 모델 추가: `queued` / `running` / `completed` / `failed` / `cancelled`
  - 작업별 `stage`, `message`, `progress_pct`, `result`, `error`, `metadata` 추적 지원
  - `TaskManager.create()`, `cancel()`, `get()`, `list()`로 장시간 작업 실행/취소/조회 흐름 공통화
- **공통 태스크 상태 API** (`backend/api/routes/tasks.py`)
  - `GET /api/tasks` — 등록된 백그라운드 작업 목록 조회
  - `GET /api/tasks/{task_id}` — 단일 작업 상태 조회
  - `POST /api/tasks/{task_id}/cancel` — 작업 취소 요청
- **요약 조회 API** (`backend/api/routes/summaries.py`, `backend/api/summary_store.py`)
  - `GET /api/summaries/{summary_id}` 추가
  - `data/summaries/{term}/{course}/{week}/{lecture}.md` 형식의 신규 요약 저장 위치 조회 지원
  - 기존 다운로드 폴더의 `{lecture}_summarized.txt` 요약 파일도 fallback으로 조회
  - summary id는 파일 경로를 직접 노출하지 않도록 URL-safe base64로 인코딩
- **강의 상세 요약 메타데이터** (`backend/api/routes/courses.py`)
  - 강의별 `has_summary`, `summary_id`, `summary` 필드 추가
  - 완료된 강의에 요약 파일이 있으면 프론트에서 “요약 내용 보기” 버튼을 표시할 수 있도록 연결
- **요약 상세 화면** (`frontend/index.html`, `frontend/js/app.js`)
  - 강의 상세 화면에서 완료+요약 존재 강의에 “요약 내용 보기” 버튼 표시
  - 요약 상세 페이지에서 AI 요약 내용을 마크다운 스타일로 렌더링
  - 마크다운 렌더러는 DOM 생성 + `textContent` 기반으로 동작해 요약 본문 HTML 주입을 방지
- **영상 다운로드 웹 연결** (`src/downloader/pipeline.py`, `backend/api/routes/tasks.py`, `frontend/js/app.js`)
  - `POST /api/tasks/download`로 수동 영상 다운로드 task 시작
  - 설정값에 따라 `mp4` / `mp3` / `both` 저장 지원
  - 완료된 강의 row에 “영상 다운로드” 버튼과 진행 상태 표시 추가
  - 재생 완료 후 자동 다운로드 설정이 켜져 있으면 플레이어 완료 감지 시 다운로드 task 자동 시작

#### 변경
- **웹 재생/자동 모드 태스크 연결** (`backend/api/routes/player.py`, `backend/api/routes/auto.py`)
  - `asyncio.create_task()` 직접 호출을 `task_manager.create()` 기반으로 전환
  - 재생 시작/자동 모드 시작 응답에 `task_id` 반환
  - `/api/player/status`, `/api/auto/status`에서 현재 연결된 task id 노출
  - 로그아웃/중지 시 공통 task manager cancellation 경로 사용
- **프론트 구조 결정: vanilla 유지 + ES module 분리**
  - 기존 단일 `frontend/index.html` inline script를 `frontend/js/` 모듈로 분리
  - `frontend/js/api.js`: API 호출/timeout 처리
  - `frontend/js/utils.js`: DOM selector, escape, time formatting
  - `frontend/js/markdown.js`: 안전한 마크다운 렌더링
  - `frontend/js/state.js`: 전역 앱 상태
  - `frontend/js/app.js`: 페이지 라우팅/이벤트 바인딩/화면 로직
  - `frontend/Dockerfile`, `docker-compose.yml`에 `/js` 정적 파일 배포/개발 마운트 추가
- **강의 상세 UX 개선**
  - 강의 목록 하단 패널 대신 별도 강의 상세 페이지로 전환
  - “강의 목록으로” / “주차별 강의로” 복귀 동선 추가
  - 과목 카드에 키보드 접근성(`role="button"`, `tabindex`) 보강
- **다운로드 설정 UI 및 저장 정책**
  - 설정에 “영상 다운로드” ON/OFF와 “영상 재생 완료 후 자동 다운로드” ON/OFF 추가
  - 영상 다운로드 ON일 때만 확장자 선택(`mp4` / `mp3` / `both`)과 다운로드 경로 입력 활성화
  - 자동 다운로드 OFF일 때 STT/AI 요약 설정 섹션 숨김 및 백엔드 저장 시 `false` 강제
  - Docker 기본 다운로드 경로를 `/download`로 정리하고 호스트 `/download` 마운트 추가
- **`.env` 설정 잔재 제거**
  - `.env.example` 삭제 및 `.env` 마이그레이션 코드 제거
  - README/Gemini/Telegram 문서를 SQLite 설정 DB 기준으로 정리
  - LMS 계정은 DB에서 자동 로드하지 않고 현재 로그인 세션 메모리에만 유지
  - DB에 과거 LMS credential이 남아 있어도 자동 로그인하지 않도록 CLI 자동 로그인 경로 제거
- **개발 잔재 정리**
  - 미사용 `design-sample.html` 제거

#### 테스트
- **`tests/test_task_manager.py`**
  - 공통 task manager 완료/취소 상태 전이 검증
- **`tests/test_web_summaries.py`**
  - 강의 상세 API의 요약 파일 감지 검증
  - 요약 조회 API의 마크다운 읽기 검증
- **`tests/test_web_download.py`**
  - 다운로드 task 생성, 재생 중 다운로드 차단, 다운로드 비활성 설정 차단 검증
- **`tests/test_web_settings.py`**
  - 다운로드/자동 다운로드 토글에 따른 STT/AI 종속 설정 강제 검증
- **`tests/test_config.py`**
  - DB에 LMS credential이 남아 있어도 자동 로그인용으로 로드하지 않는지 검증
  - 설정 reload가 현재 세션 메모리 credential은 유지하는지 검증
- 기존 웹 auth/player 테스트의 app_state reset 범위를 task id/auto task까지 확장

#### 검증
- `node --check frontend/js/*.js` — 통과
- `uv run pytest` — 50 passed
- `uv run ruff check .` — All checks passed
- `docker compose config` — 통과

## [v26.04.06] - 2026-04-14

### OpenAI 제거 — Gemini 단일 요약 엔진으로 통합

#### 변경
- **`src/summarizer/summarizer.py`** — `_summarize_openai()` 함수 및 `elif agent == "openai"` 분기 제거, docstring Gemini 전용으로 수정
- **`src/config.py`** — `OPENAI_API_KEY` 클래스 속성·로드·저장 로직 제거, `save_settings()`의 ai_agent 분기를 Gemini 단일 경로로 단순화
- **`src/ui/auto.py`** / **`src/ui/download.py`** — `Config.OPENAI_API_KEY` 참조 제거, `api_key = Config.GOOGLE_API_KEY` / `model = Config.GEMINI_MODEL` 직접 사용
- **`backend/api/routes/settings.py`** — `_SENSITIVE`에서 `OPENAI_API_KEY` 제거, `SettingsUpdate` 모델에서 `OPENAI_API_KEY` 필드 제거
- **`frontend/index.html`** — AI 에이전트 select에서 OpenAI 옵션 제거, OpenAI API Key 입력 필드 제거
- **`tests/test_summarizer.py`** — `test_summarize_openai_path` 테스트 제거
- **`pyproject.toml`** — `openai>=1.0.0` 의존성 제거
- **`uv.lock`** — openai 패키지 및 관련 의존성 제거 (69 패키지로 축소)

## [v26.04.05] - 2026-04-14

### 강의 목록 학기 선택 UI 추가

#### 추가
- **`GET /api/courses/terms`** (`backend/api/routes/courses.py`)
  - 현재 학기: 로드된 과목 목록에서 최빈 term 자동 감지
  - 과거 학기: `data/summaries/{term}/` 디렉터리 스캔 — 요약 마크다운이 저장된 학기만 반환
  - 현재 과목이 미로드 상태면 `current_term`은 빈 문자열 반환 (클라이언트 폴백)
- **학기 선택 탭 UI** (`frontend/index.html`)
  - 강의 목록 페이지 최상단에 학기 탭 영역 추가 (`#term-selector`)
  - 과거 학기 요약 기록이 없으면 탭 영역 자체를 숨김 — 현재 UX 변화 없음
  - 과거 학기가 있으면 인디고 pill 탭으로 현재/과거 학기 선택 가능
  - 학기 전환 시 강의 상세 패널 자동 닫힘
- **`loadTerms()` / `switchTerm()` / `loadSummaryTerm()`** (`frontend/index.html`)
  - `loadTerms()`: terms API 호출 후 탭 동적 생성
  - `switchTerm(term)`: 탭 활성 상태 갱신, 현재 학기면 `loadCourses()` / 과거면 `loadSummaryTerm()`
  - `loadSummaryTerm(term)`: 요약 기능 구현 전 안내 placeholder 표시 — 추후 요약 API 연결 예정

## [v26.04.04] - 2026-04-14

### 대시보드 UX 개선 및 보안 강화

#### 수정
- **대시보드 통계 초기 로딩 문제** (`frontend/index.html`)
  - 로그인 직후 대시보드 진입 시 통계가 0/0으로 잘못 표시되던 문제 수정
  - `loadStats()` 호출 시 백엔드 `details`가 비어있으면 `GET /api/courses`를 먼저 호출해 채운 뒤 통계를 재조회하도록 개선
  - 이미 과목이 로드된 세션에서는 추가 요청 없이 즉시 통계 갱신 유지
- **로그아웃 버튼 가시성** (`frontend/index.html`)
  - 페이지 내용이 길어질 때 로그아웃 버튼이 화면 밖으로 밀려 보이지 않던 문제 수정
  - `#app-shell`을 `min-h-screen` → `h-screen overflow-hidden`으로, `aside`에 `overflow-y-auto` 추가
  - 사이드바가 뷰포트 내에서 독립 스크롤하므로 어느 페이지에서도 로그아웃 버튼 항상 접근 가능
- **로그아웃 시 로그인 폼 초기화** (`frontend/index.html`)
  - `showLogin()` 진입 시 학번·비밀번호 입력창과 오류 메시지를 초기화
  - 로그아웃 후 잔류 자격증명으로 재로그인 가능하던 문제 수정
  - 세션 만료 등 모든 로그인 화면 전환 경로에 일괄 적용
- **Settings API 인증 추가** (`backend/api/routes/settings.py`)
  - `GET /api/settings`, `PUT /api/settings` 모두 `_require_auth()` 추가
  - 비로그인 상태에서 설정 조회/변경 시 401 반환
- **Auto status API 인증 추가** (`backend/api/routes/auto.py`)
  - `GET /api/auto/status`에 `_require_auth()` 추가 (start/stop은 기존에 이미 인증 적용)
  - `GET /api/player/status`는 로컬 단일 사용자 서비스 특성상 공개 유지
- **프론트 XSS/HTML Injection 방어** (`frontend/index.html`)
  - `esc()` 헬퍼 추가 — `div.textContent` 기반 HTML 특수문자 이스케이프
  - `renderCourseCards()`: `course.name`, `course.term` → `esc()` 적용
  - `loadCourseDetail()`: `week.title` → `esc()`, 강의 row `data-*` 속성은 `element.dataset` 직접 할당
  - `lec.title`, `lec.duration` → `textContent` 직접 할당, `lec.completion` → 화이트리스트 검증
  - 오류 메시지 div의 `err.message` → `esc()` 적용

## [v26.04.03] - 2026-04-03

### 웹 재생 안정성 및 피드백 보강

#### 추가
- **웹 재생 상태 확장** (`backend/api/state.py`)
  - `PlaybackProgress.status`: `idle` / `playing` / `completed` / `error` / `stopped` 상태 구분
  - `PlaybackProgress.log_path`: 웹 재생 실패 시 저장된 진단 로그 경로 노출
- **웹 재생 결과 처리 강화** (`backend/api/routes/player.py`)
  - `play_lecture()` 반환값을 검사해 완료/오류/중지 상태를 명확히 반영
  - 재생 실패 시 `logs/*_web_play.log` 진단 로그 저장
  - 재생 완료 시 캐시된 강의 항목의 `completion`을 즉시 `completed`로 갱신
- **대시보드 재생 피드백 UI** (`frontend/index.html`)
  - 재생 완료/중지/실패 메시지 표시
  - 실패 시 `/api/player/status`의 `error`와 `log_path` 표시
  - 재생 완료 감지 후 통계와 강의 목록 캐시 자동 갱신
- **웹 player route 회귀 테스트** (`tests/test_web_player.py`)
  - 재생 완료 후 강의 completion 갱신 검증
  - 재생 오류가 status/error/log_path에 유지되는지 검증
- **로그인 실패/지연 처리 보강** (`backend/api/routes/auth.py`, `frontend/index.html`)
  - 백엔드 로그인 시도에 45초 제한을 적용해 Playwright 로그인 대기가 무한히 이어지지 않도록 함
  - cancellation에 즉시 응답하지 않는 Playwright 작업도 timeout 시 사용자 응답을 막지 않도록 처리
  - 잘못된 계정/비밀번호 입력 시 SSO 로그인 폼 잔류, alert, 오류 문구를 짧은 폴링으로 감지해 실패 메시지를 더 빠르게 반환 (`src/auth/login.py`)
  - 로그인 성공/실패 판정 단위 테스트 추가 (`tests/test_login.py`) — 폼 잔류 시 빠른 실패, URL 전환 시 성공 시나리오 검증
  - 프론트 로그인 요청에 60초 timeout을 적용하고 실패/timeout 메시지를 로그인 카드에 표시
  - 학번/비밀번호 미입력 시 즉시 경고 메시지 표시
- **로컬 HTTPS 지원** (`frontend/nginx.conf`, `docker-compose.yml`)
  - nginx가 443/TLS를 직접 처리하고 `http://localhost:3000`을 `https://localhost:3443`으로 리다이렉트
  - backend 포트 `8000`은 로컬 호스트에만 바인딩해 브라우저 트래픽은 nginx HTTPS 프록시를 거치도록 조정
  - 최소 보안 헤더(HSTS, nosniff, SAMEORIGIN, Referrer-Policy) 추가
  - stale inline JS 캐시 방지를 위해 정적 응답에 `Cache-Control: no-store` 적용
- **로컬 인증서 생성 도구/문서**
  - `scripts/generate-local-cert.sh`: self-signed localhost 인증서 생성
  - `docs/https-local.md`: HTTPS 실행 및 인증서 신뢰 안내
  - `certs/.gitkeep`: 인증서 디렉터리만 추적하고 실제 인증서/키는 gitignore로 제외

#### 변경
- `POST /api/player/stop`에 로그인 상태 검사를 추가해 비인증 중지 요청을 차단
- backend/test 코드의 Ruff 지적 사항 정리
  - import 정렬
  - `HTTPException` 재발생 원인 명시 (`from None` / `from e`)
  - `Optional[...]` 타입 표기를 `... | None`으로 변경
  - 미사용 import 제거
- `docs/web-completeness-checklist.md`의 완료 항목을 체크 및 취소선으로 표시
- 로컬 HTTPS 인증서 실파일(`certs/local.crt`, `certs/local.key`)을 git 대상에서 제외

#### 검증
- `uv run pytest` — 41 passed
- `uv run ruff check .` — All checks passed
- FastAPI smoke 확인
  - `GET /api/health` → 200
  - `GET /api/auth/status` → 200
  - `GET /api/player/status` → 200
  - 비로그인 `POST /api/player/stop` → 401
  - nginx 설정 검증(`nginx -t`) → successful
  - `docker compose build frontend` → successful

#### 남은 확인
- 실제 LMS 계정으로 재생 성공/실패/중지 케이스 수동 검증 필요
- 브라우저에서 self-signed 인증서 경고 수락 또는 trust store 등록 필요
- 재생 완료 후 LMS 서버 출석 반영까지 실제 확인 필요

---

## [v26.04.02] - 2026-04-02

### 웹 대시보드 (Docker 풀스택 구성)

#### 추가
- **FastAPI 백엔드** (`backend/`)
  - `backend/main.py`: FastAPI 앱 진입점, 앱 시작 시 DB 초기화 및 `Config.load()` 호출
  - `backend/api/state.py`: 전역 앱 상태 (Playwright 세션, 재생 상태)
  - `backend/api/routes/auth.py`: `POST /api/auth/login|logout`, `GET /api/auth/status`
  - `backend/api/routes/courses.py`: `GET /api/courses`, `/api/courses/{id}`, `/api/courses/stats`, `POST /api/courses/refresh`
  - `backend/api/routes/player.py`: `POST /api/player/play|stop`, `GET /api/player/status`
  - `backend/api/routes/settings.py`: `GET|PUT /api/settings`
- **nginx 프론트엔드** (`frontend/`)
  - `frontend/index.html`: SPA 웹 대시보드 (로그인 / 대시보드 / 강의목록 / 설정)
  - `frontend/nginx.conf`: 정적 파일 서빙 + `/api/*` → 백엔드 프록시
  - `frontend/Dockerfile`: nginx:alpine 기반
- **Docker Compose 풀스택 구성** (`docker-compose.yml`)
  - `backend`: FastAPI + Playwright, 소스 볼륨 마운트 + `--reload` 핫 리로드
  - `frontend`: nginx, HTML/nginx.conf 볼륨 마운트로 재빌드 없이 즉시 반영
- **의존성 추가** (`pyproject.toml`): `fastapi>=0.115.0`, `uvicorn[standard]>=0.32.0`
- `uv.lock` 재생성

#### 변경
- `backend/Dockerfile`: ENTRYPOINT/CMD 분리 — `docker-compose.yml`의 `command:`로 오버라이드 가능
- 루트 `Dockerfile` (TUI 전용) 제거 — 웹 대시보드로 대체

---

## [v26.04.01] - 2026-04-01

### 초기 구성

study-helper(HelloJamong/study-helper) 프로젝트에서 마이그레이션.

### 추가
- **SQLite 기반 설정 저장소** (`src/db.py`)
  - 기존 `.env` 파일 방식에서 `data/app.db`로 전환
  - `get / set / set_many` key-value API
  - `migrate_from_env()`: 기존 `.env` 보유 시 최초 실행 시 자동 마이그레이션
- **`Config.load()`** (`src/config.py`)
  - 클래스 속성을 앱 시작 시 DB에서 일괄 로드하는 명시적 초기화 메서드 추가
  - `python-dotenv` 의존성 제거 (`pyproject.toml`)
- **텔레그램 알림** (`src/notifier/`)
  - 재생 완료·실패 알림 (`telegram_notifier.py`)
  - 마감 임박 항목 감지 및 알림 (`deadline_checker.py`)
- **자동 모드** (`src/ui/auto.py`): 미완료 강의 일괄 재생
- **버전 체크** (`src/updater.py`): 과목 로딩과 병렬로 GitHub 최신 버전 확인
- **STT 엔진**: faster-whisper (CTranslate2 기반, torch 불필요)
- **GitHub Actions 워크플로우** (CI, Docker 릴리즈) — 재건 중 자동 실행 비활성화
