FROM python:3.11-slim AS build
WORKDIR /app
COPY pyproject.toml .
COPY src ./src
RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir .
FROM python:3.11-slim
ENV PATH=/opt/venv/bin:$PATH PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=build /opt/venv /opt/venv
COPY migrations ./migrations
COPY alembic.ini .
RUN useradd --uid 10001 --create-home gate
USER 10001
EXPOSE 8080
HEALTHCHECK CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=2)"]
CMD ["python","-m","gatelog"]
