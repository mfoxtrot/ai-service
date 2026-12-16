FROM python:3.12-slim

WORKDIR /app

COPY packages/backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY packages/backend/app ./app
COPY packages/contract ./contract
COPY packages/web ./web
COPY packages/shared ./shared

ENV WEB_DIR=/app/web \
    SHARED_DIR=/app/shared \
    CONTRACT_DIR=/app/contract/schemas \
    DB_PATH=/data/ai-service.db

VOLUME /data
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
