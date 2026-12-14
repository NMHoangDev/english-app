FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TOEIC_DB_PATH=/app/data/toeic650.db

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN mkdir -p /app/data /app/media/audio /app/media/images /app/data/recordings

EXPOSE 8020

CMD ["sh", "-c", "if [ ! -f \"$TOEIC_DB_PATH\" ]; then python scripts/seed_toeic_bank.py && python scripts/seed_2026_upgrade.py; fi && python scripts/seed_communication_bank.py && python scripts/seed_syllabus_upgrade.py && exec uvicorn app:app --host 0.0.0.0 --port ${PORT:-8020}"]
