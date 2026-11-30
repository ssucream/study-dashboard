FROM python:3.11-slim-bookworm

RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

COPY pyproject.toml uv.lock* ./

RUN pip install --no-cache-dir --upgrade pip wheel setuptools

RUN uv sync --frozen --no-dev

# Playwright 내장 Chromium만 설치 — 아키텍처(amd64/arm64)와 관계없이 같은 브라우저로 실행한다.
# 브라우저는 이미지에 고정한다. 예전 compose의 playwright-cache 볼륨(/root/.cache/ms-playwright)이
# 남아 있어도 가려지지 않도록 볼륨 밖 경로에 설치한다.
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright
RUN uv run playwright install --with-deps chromium

COPY src/ ./src/
COPY backend/ ./backend/
COPY CHANGELOG.md ./

RUN mkdir -p /downloads \
    && mkdir -p /db \
    && mkdir -p /root/.cache/huggingface

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app

# CMD는 docker-compose의 command:로 오버라이드 가능
# 개발: command: backend.main:app --host 0.0.0.0 --port 8000 --reload
# 프로덕션: command: backend.main:app --host 0.0.0.0 --port 8000 --workers 4
ENTRYPOINT ["uv", "run", "--no-sync", "uvicorn"]
CMD ["backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
