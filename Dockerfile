FROM python:3.11-slim
WORKDIR /app

RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    gunicorn \
    langchain \
    openai \
    langchain-openai \
    "psycopg[binary]"

COPY . /app

# app.main:app (because we moved to a package)
CMD gunicorn -k uvicorn.workers.UvicornWorker -w 2 -b 0.0.0.0:${PORT:-8080} app.main:app
