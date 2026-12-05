from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MEDIA_DIR = BASE_DIR / "media"
AUDIO_DIR = MEDIA_DIR / "audio"
IMAGE_DIR = MEDIA_DIR / "images"
RECORDINGS_DIR = DATA_DIR / "recordings"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"
DB_PATH = Path(os.environ.get("TOEIC_DB_PATH", str(DATA_DIR / "toeic650.db")))


def ensure_directories() -> None:
    for d in (DATA_DIR, AUDIO_DIR, IMAGE_DIR, RECORDINGS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    ensure_directories()
    target = db_path or DB_PATH
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        # Di trú cột day_number trước khi schema.sql tạo idx_vocab_day trên DB cũ
        has_vocab = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='vocab_items'"
        ).fetchone()
        if has_vocab:
            cols = [r[1] for r in conn.execute("PRAGMA table_info(vocab_items)").fetchall()]
            if "day_number" not in cols:
                conn.execute("ALTER TABLE vocab_items ADD COLUMN day_number INTEGER DEFAULT 1;")
                conn.commit()
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        vn_now = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d")
        existing_rem = conn.execute("SELECT id FROM reminder_settings WHERE id = 1").fetchone()
        if not existing_rem:
            smtp_user = os.environ.get("TOEIC_SMTP_USER", "").strip()
            smtp_pass = os.environ.get("TOEIC_SMTP_PASSWORD", "").strip()
            recipient = os.environ.get("TOEIC_MAIL_TO", smtp_user).strip()
            smtp_host = os.environ.get("TOEIC_SMTP_HOST", "smtp.gmail.com").strip()
            smtp_port = int(os.environ.get("TOEIC_SMTP_PORT", "587"))
            public_url = os.environ.get("TOEIC_PUBLIC_URL", "http://127.0.0.1:3020").strip()
            auto_enabled = 1 if (smtp_user and smtp_pass and recipient) else 0
            conn.execute(
                """
                INSERT INTO reminder_settings (
                    id, enabled, recipient_email, smtp_host, smtp_port,
                    smtp_user, smtp_password, public_app_url, start_date
                ) VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    auto_enabled,
                    recipient,
                    smtp_host,
                    smtp_port,
                    smtp_user,
                    smtp_pass,
                    public_url,
                    vn_now,
                ),
            )
        conn.commit()
    finally:
        conn.close()


def convert_raw_to_ets_score(correct: int, total: int, section: str) -> int:
    """
    Quy đổi số câu đúng sang thang điểm ETS TOEIC chuẩn (5 - 495 cho mỗi phần).
    Hỗ trợ cả Full Test (100 câu/phần) lẫn Mini Test hoặc Luyện từng Part bằng cách chuẩn hóa tỷ lệ về 100.
    """
    if total <= 0:
        return 5
    scaled_correct = round((correct / total) * 100)
    scaled_correct = max(0, min(100, scaled_correct))

    if section == "listening":
        # Bảng quy đổi sát thực tế ETS Listening (100 câu -> 5..495)
        if scaled_correct <= 6:
            return 5
        if scaled_correct >= 93:
            return 495
        raw_score = 5 + round((scaled_correct - 6) * (490 / 87) / 5) * 5
        return max(5, min(495, raw_score))

    # Reading (100 câu -> 5..495) — đường cong ETS Reading khắt khe hơn nhẹ ở dải thấp
    if scaled_correct <= 9:
        return 5
    if scaled_correct >= 97:
        return 495
    raw_score = 5 + round((scaled_correct - 9) * (490 / 88) / 5) * 5
    return max(5, min(495, raw_score))


def sm2_schedule(
    quality: int,
    ease_factor: float,
    interval_days: int,
    repetitions: int,
    lapses: int,
) -> dict[str, Any]:
    """
    Thuật toán lặp lại ngắt quãng SuperMemo-2 (SM-2) cho ôn tập từ vựng.
    quality: 1 (Again/Quên), 3 (Hard/Khó), 4 (Good/Nhớ tốt), 5 (Easy/Quá dễ)
    """
    q = max(0, min(5, int(quality)))
    ef = float(ease_factor or 2.5)
    reps = int(repetitions or 0)
    interval = int(interval_days or 0)
    lapse_count = int(lapses or 0)

    if q < 3:
        reps = 0
        interval = 1
        lapse_count += 1
    else:
        if reps == 0:
            interval = 1
        elif reps == 1:
            interval = 6
        else:
            interval = max(1, round(interval * ef))
        reps += 1

    ef = ef + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    ef = max(1.3, round(ef, 2))

    now = datetime.now(timezone.utc)
    if q == 1:
        next_dt = now + timedelta(minutes=10)
    else:
        next_dt = now + timedelta(days=interval)

    return {
        "ease_factor": ef,
        "interval_days": interval,
        "repetitions": reps,
        "lapses": lapse_count,
        "last_reviewed_at": now.isoformat(),
        "next_review_at": next_dt.isoformat(),
    }


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    d = dict(row)
    for key in (
        "options_json",
        "distractor_analysis_json",
        "key_vocab_json",
        "part_breakdown_json",
        "examples_json",
        "info_card_json",
        "key_phrases_json",
        "word_diff_json",
        "extracted_notes_json",
        "formulas_json",
        "signal_words_json",
        "keywords_json",
        "email_context_json",
        "keyword_hits_json",
        "suggestions_json",
    ):
        if key in d and isinstance(d[key], str):
            try:
                d[key[:-5]] = json.loads(d[key])
            except json.JSONDecodeError:
                d[key[:-5]] = {} if key.endswith("_json") else []
    return d
