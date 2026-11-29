FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.9.28 /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never UV_NO_CACHE=1

WORKDIR /app

# install the library
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev

COPY main.py ./
COPY src ./src

# setting the environment variable
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    GRADIO_SERVER_NAME=0.0.0.0 \
    GRADIO_SERVER_PORT=7860 \
    GRADIO_ANALYTICS_ENABLED=False \
    METRICS_PORT=8000

EXPOSE 7860

CMD ["python", "main.py"]
