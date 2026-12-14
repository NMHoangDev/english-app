from __future__ import annotations

import asyncio
import hashlib
import json
import os
import re
import sys
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

import certifi
from fastapi import FastAPI, File, Form, Header, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

_CA_PATH = certifi.where()
os.environ["SSL_CERT_FILE"] = _CA_PATH
os.environ["REQUESTS_CA_BUNDLE"] = _CA_PATH

BACKEND_DIR = Path(__file__).resolve().parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from db.database import (
    AUDIO_DIR,
    IMAGE_DIR,
    RECORDINGS_DIR,
    convert_raw_to_ets_score,
    ensure_directories,
    get_connection,
    init_db,
    row_to_dict,
    sm2_schedule,
)
from services.agent_reach_harvester import (
    get_channels_health,
    harvest_study_resources,
    read_url_content,
)
from services.audio_generator import synthesize_line_async
from services.email_service import (
    render_reminder_email,
    run_due_reminders_once,
    send_and_log_reminder,
)
from services.speech_evaluator import evaluate_speaking_audio
from services.study_planner import (
    _parse_comm_topic,
    build_daily_study_plan,
    compute_study_day,
    vn_now,
)
from services.writing_evaluator import evaluate_writing_submission

ensure_directories()
init_db()


def _ensure_communication_bank_seeded() -> None:
    conn = get_connection()
    try:
        cnt = conn.execute("SELECT COUNT(*) FROM communication_topics").fetchone()[0]
        if cnt == 0:
            from scripts.seed_communication_bank import seed_communication_bank

            seed_communication_bank(conn)
        spk_cnt = conn.execute("SELECT COUNT(*) FROM speaking_prompts").fetchone()[0]
        wrt_cnt = conn.execute("SELECT COUNT(*) FROM writing_prompts").fetchone()[0]
        v_topics = conn.execute("SELECT COUNT(DISTINCT topic) FROM vocab_items").fetchone()[0]
        if spk_cnt < 30 or wrt_cnt < 20 or v_topics > 20:
            from scripts.seed_syllabus_upgrade import seed_syllabus_upgrade

            seed_syllabus_upgrade(conn)
    except Exception:
        pass
    finally:
        conn.close()


_ensure_communication_bank_seeded()


def _scheduler_tick() -> None:
    conn = get_connection()
    try:
        run_due_reminders_once(conn)
    finally:
        conn.close()


async def _reminder_scheduler_loop() -> None:
    while True:
        try:
            await asyncio.to_thread(_scheduler_tick)
        except Exception:
            pass
        await asyncio.sleep(30)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    task = asyncio.create_task(_reminder_scheduler_loop())
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="Aevum TOEIC 650+ Mastery API",
    version="1.1.0",
    description="Local-first TOEIC 650+ Exam, Native Audio, Grammar, Speaking AI, SRS & Email Coach API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/media/audio", StaticFiles(directory=str(AUDIO_DIR)), name="media-audio")
app.mount("/media/images", StaticFiles(directory=str(IMAGE_DIR)), name="media-images")


class AnswerItem(BaseModel):
    question_id: str
    selected_option: str = ""
    flagged: bool = False


class SubmitExamRequest(BaseModel):
    mode: str = "exam"
    elapsed_seconds: int = 0
    answers: list[AnswerItem] = Field(default_factory=list)


class VocabCreateRequest(BaseModel):
    word: str
    ipa: str = ""
    pos: str = "n"
    meaning_vi: str
    example_en: str = ""
    example_vi: str = ""
    topic: str = "Saved from Exam"
    toeic_part: int = 5
    source_question_id: str = ""
    is_saved: int = 1


class VocabReviewRequest(BaseModel):
    quality: int = Field(..., ge=1, le=5)


class HarvestRequest(BaseModel):
    query: str
    channel: str = "web"
    limit: int = Field(default=5, ge=1, le=10)


class ReadUrlRequest(BaseModel):
    url: str


class ReminderSettingsUpdate(BaseModel):
    enabled: bool = False
    recipient_email: str = ""
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_user: str = ""
    smtp_password: str = ""
    public_app_url: str = "http://127.0.0.1:3020"
    start_date: str = ""
    morning_time: str = "07:00"
    morning_enabled: bool = True
    noon_time: str = "12:00"
    noon_enabled: bool = True
    afternoon_time: str = "15:00"
    afternoon_enabled: bool = True
    evening_time: str = "22:00"
    evening_enabled: bool = True
    attach_audio: bool = True


class ReminderTestRequest(BaseModel):
    slot: str = "morning"
    day: int | None = Field(default=None, ge=1, le=120)
    to_email: str = ""


class WritingEvaluateRequest(BaseModel):
    prompt_id: str
    submitted_text: str


@app.get("/api/health")
def health() -> dict[str, Any]:
    conn = get_connection()
    try:
        exam_cnt = conn.execute("SELECT COUNT(*) FROM exams").fetchone()[0]
        q_cnt = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        v_cnt = conn.execute("SELECT COUNT(*) FROM vocab_items").fetchone()[0]
        comm_t_cnt = conn.execute("SELECT COUNT(*) FROM communication_topics").fetchone()[0]
        comm_p_cnt = conn.execute("SELECT COUNT(*) FROM communication_phrases").fetchone()[0]
        return {
            "status": "ok",
            "exams": exam_cnt,
            "questions": q_cnt,
            "vocab": v_cnt,
            "comm_topics": comm_t_cnt,
            "comm_phrases": comm_p_cnt,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    finally:
        conn.close()


@app.get("/api/audio/tts")
async def get_tts_audio(
    text: str = Query(..., min_length=1, max_length=500),
    voice: str = Query("US_F"),
):
    """Sinh và cache audio MP3 bản xứ theo yêu cầu cho bất kỳ từ vựng/câu ví dụ nào."""
    clean_text = text.strip()
    cache_dir = AUDIO_DIR / "tts_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{voice}::{clean_text}".encode("utf-8")).hexdigest()[:14]
    out_mp3 = cache_dir / f"tts_{key}.mp3"
    if not out_mp3.exists() or out_mp3.stat().st_size < 512:
        await synthesize_line_async(clean_text, out_mp3, voice_key=voice)
    return FileResponse(str(out_mp3), media_type="audio/mpeg")


@app.get("/api/dashboard")
def get_dashboard() -> dict[str, Any]:
    conn = get_connection()
    try:
        now_iso = datetime.now(timezone.utc).isoformat()
        latest_attempt = conn.execute(
            """
            SELECT a.*, e.title AS exam_title, e.exam_type
            FROM test_attempts a
            JOIN exams e ON e.id = a.exam_id
            ORDER BY a.completed_at DESC
            LIMIT 1
            """
        ).fetchone()
        best_attempt = conn.execute(
            "SELECT MAX(total_score) AS best_score FROM test_attempts"
        ).fetchone()
        attempt_count = conn.execute("SELECT COUNT(*) FROM test_attempts").fetchone()[0]

        saved_vocab = conn.execute("SELECT COUNT(*) FROM vocab_items WHERE is_saved = 1").fetchone()[0]
        due_vocab = conn.execute(
            "SELECT COUNT(*) FROM vocab_items WHERE is_saved = 1 AND next_review_at <= ?",
            (now_iso,),
        ).fetchone()[0]
        mastered_vocab = conn.execute(
            "SELECT COUNT(*) FROM vocab_items WHERE is_saved = 1 AND repetitions >= 3"
        ).fetchone()[0]

        rm_total = conn.execute("SELECT COUNT(*) FROM roadmap_items").fetchone()[0]
        rm_done = conn.execute("SELECT COUNT(*) FROM roadmap_items WHERE is_completed = 1").fetchone()[0]
        next_roadmap = conn.execute(
            "SELECT * FROM roadmap_items WHERE is_completed = 0 ORDER BY week_number, day_number LIMIT 1"
        ).fetchone()

        speaking_count = conn.execute("SELECT COUNT(*) FROM speaking_attempts").fetchone()[0]
        avg_speaking = conn.execute("SELECT AVG(word_accuracy) FROM speaking_attempts").fetchone()[0]
        writing_count = conn.execute("SELECT COUNT(*) FROM writing_attempts").fetchone()[0]
        avg_writing = conn.execute("SELECT AVG(estimated_ets_score) FROM writing_attempts").fetchone()[0]
        exam_total = conn.execute("SELECT COUNT(*) FROM exams").fetchone()[0]

        # Tính điểm hiện tại & gợi ý phần yếu nhất
        latest_dict = row_to_dict(latest_attempt)
        weakest_hint = "Hãy làm bài Diagnostic Mini Test 50 câu để hệ thống đo chính xác điểm nền tảng hướng tới > 750."
        if latest_dict and isinstance(latest_dict.get("part_breakdown"), dict):
            bd = latest_dict["part_breakdown"]
            lowest_part = None
            lowest_rate = 101.0
            for part_key, stats in bd.items():
                tot = stats.get("total", 0)
                cor = stats.get("correct", 0)
                if tot > 0:
                    rate = (cor / tot) * 100
                    if rate < lowest_rate:
                        lowest_rate = rate
                        lowest_part = part_key
            if lowest_part is not None:
                weakest_hint = f"Phần đang yếu nhất ở lần thi gần nhất: {lowest_part} ({lowest_rate:.0f}% chính xác). Nên ưu tiên luyện lại phần này!"

        return {
            "target_score": 750,
            "exam_total": exam_total,
            "attempt_count": attempt_count,
            "best_score": best_attempt["best_score"] or 0 if best_attempt else 0,
            "latest_attempt": latest_dict,
            "vocab_stats": {
                "saved_count": saved_vocab,
                "due_count": due_vocab,
                "mastered_count": mastered_vocab,
                "total_library": conn.execute("SELECT COUNT(*) FROM vocab_items").fetchone()[0],
            },
            "roadmap_stats": {
                "total": rm_total,
                "completed": rm_done,
                "percent": round((rm_done / rm_total) * 100) if rm_total else 0,
                "next_item": row_to_dict(next_roadmap),
            },
            "speaking_stats": {
                "attempts": speaking_count,
                "avg_accuracy": round(float(avg_speaking or 0), 1),
            },
            "writing_stats": {
                "attempts": writing_count,
                "avg_ets_score": round(float(avg_writing or 0)),
            },
            "weakest_hint": weakest_hint,
        }
    finally:
        conn.close()


@app.get("/api/exams/stats")
def get_exams_stats() -> dict[str, Any]:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT exam_type, COUNT(*) AS cnt FROM exams GROUP BY exam_type"
        ).fetchall()
        by_type = {r["exam_type"]: r["cnt"] for r in rows}
        return {"total": sum(by_type.values()), "by_type": by_type}
    finally:
        conn.close()


@app.get("/api/exams")
def list_exams(
    exam_type: str = Query("ALL"),
    search: str = Query(""),
    target_min: int = Query(0, ge=0),
    limit: int = Query(250, ge=1, le=500),
    offset: int = Query(0, ge=0),
) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        where: list[str] = []
        params: list[Any] = []
        if exam_type and exam_type != "ALL":
            where.append("e.exam_type = ?")
            params.append(exam_type)
        if target_min > 0:
            where.append("e.target_score >= ?")
            params.append(target_min)
        if search.strip():
            like = f"%{search.strip()}%"
            where.append("(e.title LIKE ? OR e.subtitle LIKE ? OR e.id LIKE ?)")
            params.extend([like, like, like])
        clause = f"WHERE {' AND '.join(where)}" if where else ""
        rows = conn.execute(
            f"""
            SELECT e.*,
              (SELECT COUNT(*) FROM test_attempts t WHERE t.exam_id = e.id) AS attempt_count,
              (SELECT MAX(total_score) FROM test_attempts t WHERE t.exam_id = e.id) AS best_score
            FROM exams e
            {clause}
            ORDER BY CASE e.exam_type
              WHEN 'full_test' THEN 1
              WHEN 'mini_test' THEN 2
              WHEN 'listening_drill' THEN 3
              WHEN 'reading_grammar' THEN 4
              WHEN 'audio_word_pick' THEN 5
              WHEN 'four_skill_mix' THEN 6
              WHEN 'grammar_drill' THEN 7
              ELSE 8 END, e.id ASC
            LIMIT ? OFFSET ?
            """,
            (*params, limit, offset),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/api/exams/{exam_id}")
def get_exam_detail(exam_id: str) -> dict[str, Any]:
    conn = get_connection()
    try:
        exam = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
        if not exam:
            raise HTTPException(status_code=404, detail="Không tìm thấy đề thi")
        q_rows = conn.execute(
            "SELECT * FROM questions WHERE exam_id = ? ORDER BY question_number ASC",
            (exam_id,),
        ).fetchall()
        questions = [row_to_dict(r) for r in q_rows]
        return {
            "exam": dict(exam),
            "questions": questions,
        }
    finally:
        conn.close()


@app.post("/api/exams/{exam_id}/submit")
def submit_exam(exam_id: str, payload: SubmitExamRequest) -> dict[str, Any]:
    conn = get_connection()
    try:
        exam = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
        if not exam:
            raise HTTPException(status_code=404, detail="Không tìm thấy đề thi")

        q_rows = conn.execute(
            "SELECT * FROM questions WHERE exam_id = ? ORDER BY question_number ASC",
            (exam_id,),
        ).fetchall()
        answer_map = {a.question_id: a for a in payload.answers}

        listening_parts = {0, 1, 2, 3, 4}
        l_correct = 0
        l_total = 0
        r_correct = 0
        r_total = 0
        part_breakdown: dict[str, dict[str, int]] = {}
        attempt_id = f"att_{uuid.uuid4().hex[:12]}"
        graded_items: list[dict[str, Any]] = []

        conn.execute(
            """
            INSERT INTO test_attempts (
                id, exam_id, mode, listening_correct, reading_correct,
                listening_total, reading_total, listening_score, reading_score,
                total_score, elapsed_seconds, part_breakdown_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                attempt_id,
                exam_id,
                payload.mode,
                0,
                0,
                0,
                0,
                5,
                5,
                10,
                payload.elapsed_seconds,
                "{}",
            ),
        )

        for q in q_rows:
            qd = row_to_dict(q)
            qid = qd["id"]
            part = int(qd["part"])
            ans = answer_map.get(qid)
            selected = (ans.selected_option if ans else "").strip().upper()
            flagged = 1 if (ans and ans.flagged) else 0
            is_correct = 1 if selected and selected == qd["correct_option"] else 0

            p_label = "Audio Word-Pick" if part == 0 else f"Part {part}"
            if p_label not in part_breakdown:
                part_breakdown[p_label] = {"correct": 0, "total": 0}
            part_breakdown[p_label]["total"] += 1
            part_breakdown[p_label]["correct"] += is_correct

            if part in listening_parts:
                l_total += 1
                l_correct += is_correct
            else:
                r_total += 1
                r_correct += is_correct

            conn.execute(
                """
                INSERT INTO attempt_answers (id, attempt_id, question_id, selected_option, is_correct, flagged)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (f"aa_{uuid.uuid4().hex[:12]}", attempt_id, qid, selected, is_correct, flagged),
            )
            qd["selected_option"] = selected
            qd["is_correct"] = bool(is_correct)
            qd["flagged"] = bool(flagged)
            graded_items.append(qd)

        l_score = convert_raw_to_ets_score(l_correct, l_total, "listening") if l_total > 0 else 0
        r_score = convert_raw_to_ets_score(r_correct, r_total, "reading") if r_total > 0 else 0
        if l_total > 0 and r_total > 0:
            total_score = l_score + r_score
        elif l_total > 0:
            total_score = l_score * 2
        else:
            total_score = r_score * 2

        conn.execute(
            """
            UPDATE test_attempts
            SET listening_correct = ?, reading_correct = ?,
                listening_total = ?, reading_total = ?,
                listening_score = ?, reading_score = ?,
                total_score = ?, part_breakdown_json = ?
            WHERE id = ?
            """,
            (
                l_correct,
                r_correct,
                l_total,
                r_total,
                l_score,
                r_score,
                total_score,
                json.dumps(part_breakdown, ensure_ascii=False),
                attempt_id,
            ),
        )
        conn.commit()

        return {
            "attempt": {
                "id": attempt_id,
                "exam_id": exam_id,
                "exam_title": exam["title"],
                "listening_correct": l_correct,
                "listening_total": l_total,
                "reading_correct": r_correct,
                "reading_total": r_total,
                "listening_score": l_score,
                "reading_score": r_score,
                "total_score": total_score,
                "elapsed_seconds": payload.elapsed_seconds,
                "part_breakdown": part_breakdown,
            },
            "questions": graded_items,
        }
    finally:
        conn.close()


@app.get("/api/attempts")
def list_attempts() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT a.*, e.title AS exam_title, e.exam_type
            FROM test_attempts a
            JOIN exams e ON e.id = a.exam_id
            ORDER BY a.completed_at DESC
            LIMIT 30
            """
        ).fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/api/attempts/{attempt_id}")
def get_attempt_detail(attempt_id: str) -> dict[str, Any]:
    conn = get_connection()
    try:
        att = conn.execute(
            """
            SELECT a.*, e.title AS exam_title, e.exam_type
            FROM test_attempts a
            JOIN exams e ON e.id = a.exam_id
            WHERE a.id = ?
            """,
            (attempt_id,),
        ).fetchone()
        if not att:
            raise HTTPException(status_code=404, detail="Không tìm thấy lịch sử bài làm")
        rows = conn.execute(
            """
            SELECT q.*, aa.selected_option, aa.is_correct, aa.flagged
            FROM attempt_answers aa
            JOIN questions q ON q.id = aa.question_id
            WHERE aa.attempt_id = ?
            ORDER BY q.question_number ASC
            """,
            (attempt_id,),
        ).fetchall()
        return {
            "attempt": row_to_dict(att),
            "questions": [row_to_dict(r) for r in rows],
        }
    finally:
        conn.close()


@app.get("/api/grammar/topics")
def list_grammar_topics() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT t.topic AS topic,
                   COUNT(q.id) AS count,
                   t.order_index,
                   t.summary_vi, t.formulas_json, t.signal_words_json, t.examples_json, t.traps_vi
            FROM grammar_theories t
            JOIN questions q ON q.grammar_topic = t.topic AND q.part IN (5, 6)
            GROUP BY t.topic
            ORDER BY t.order_index ASC
            """
        ).fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/api/grammar/questions")
def list_grammar_questions(
    topic: str = Query(""),
    limit: int = Query(25, ge=1, le=300),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    conn = get_connection()
    try:
        theory = None
        if topic:
            t_row = conn.execute("SELECT * FROM grammar_theories WHERE topic = ?", (topic,)).fetchone()
            theory = row_to_dict(t_row)
            total = conn.execute(
                "SELECT COUNT(*) FROM questions WHERE part IN (5, 6) AND grammar_topic = ?",
                (topic,),
            ).fetchone()[0]
            rows = conn.execute(
                """
                SELECT * FROM questions
                WHERE part IN (5, 6) AND grammar_topic = ?
                ORDER BY exam_id DESC, question_number ASC
                LIMIT ? OFFSET ?
                """,
                (topic, limit, offset),
            ).fetchall()
        else:
            total = conn.execute(
                "SELECT COUNT(*) FROM questions WHERE part IN (5, 6) AND grammar_topic != ''"
            ).fetchone()[0]
            rows = conn.execute(
                """
                SELECT * FROM questions
                WHERE part IN (5, 6) AND grammar_topic != ''
                ORDER BY CASE WHEN exam_id = 'toeic_grammar_01' THEN 1 ELSE 2 END, question_number ASC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()
        return {
            "topic": topic,
            "theory": theory,
            "total": total,
            "limit": limit,
            "offset": offset,
            "items": [row_to_dict(r) for r in rows],
        }
    finally:
        conn.close()


@app.get("/api/vocab")
def list_vocab(
    saved_only: bool = Query(False),
    due_only: bool = Query(False),
    topic: str = Query(""),
    day: int = Query(0, ge=0, le=120),
    search: str = Query(""),
    limit: int = Query(200, ge=1, le=2000),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    conn = get_connection()
    try:
        now_iso = datetime.now(timezone.utc).isoformat()
        clauses = ["1=1"]
        params: list[Any] = []
        if saved_only:
            clauses.append("is_saved = 1")
        if due_only:
            clauses.append("is_saved = 1 AND next_review_at <= ?")
            params.append(now_iso)
        if topic and topic != "ALL":
            clauses.append("topic = ?")
            params.append(topic)
        if day > 0:
            clauses.append("day_number = ?")
            params.append(day)
        if search.strip():
            clauses.append("(LOWER(word) LIKE ? OR LOWER(meaning_vi) LIKE ?)")
            kw = f"%{search.strip().lower()}%"
            params.extend([kw, kw])

        where_sql = " AND ".join(clauses)
        total_matched = conn.execute(f"SELECT COUNT(*) FROM vocab_items WHERE {where_sql}", params).fetchone()[0]
        sql = f"SELECT * FROM vocab_items WHERE {where_sql} ORDER BY day_number ASC, is_saved DESC, word ASC LIMIT ? OFFSET ?"
        rows = conn.execute(sql, [*params, limit, offset]).fetchall()
        topics = [
            r[0]
            for r in conn.execute("SELECT DISTINCT topic FROM vocab_items ORDER BY topic ASC").fetchall()
        ]
        from scripts.seed_syllabus_upgrade import CORE_VOCAB_TOPICS

        meta_map = {m["topic"]: m for m in CORE_VOCAB_TOPICS}
        topic_stats = []
        for tr in conn.execute(
            """
            SELECT topic,
                   COUNT(*) AS total_words,
                   SUM(CASE WHEN is_saved = 1 THEN 1 ELSE 0 END) AS saved_words,
                   SUM(CASE WHEN repetitions >= 1 THEN 1 ELSE 0 END) AS reviewed_words
            FROM vocab_items
            GROUP BY topic
            ORDER BY total_words DESC, topic ASC
            """
        ).fetchall():
            t_name = tr["topic"]
            m = meta_map.get(t_name, {})
            topic_stats.append(
                {
                    "topic": t_name,
                    "title_vi": m.get("title_vi", t_name),
                    "summary_vi": m.get("summary_vi", ""),
                    "total_words": tr["total_words"],
                    "saved_words": tr["saved_words"],
                    "reviewed_words": tr["reviewed_words"],
                }
            )
        day_stats = [
            dict(r)
            for r in conn.execute(
                """
                SELECT day_number,
                       COUNT(*) AS total_words,
                       SUM(CASE WHEN is_saved = 1 THEN 1 ELSE 0 END) AS saved_words,
                       SUM(CASE WHEN repetitions >= 1 THEN 1 ELSE 0 END) AS reviewed_words
                FROM vocab_items
                GROUP BY day_number
                ORDER BY day_number ASC
                """
            ).fetchall()
        ]
        due_count = conn.execute(
            "SELECT COUNT(*) FROM vocab_items WHERE is_saved = 1 AND next_review_at <= ?",
            (now_iso,),
        ).fetchone()[0]
        saved_count = conn.execute("SELECT COUNT(*) FROM vocab_items WHERE is_saved = 1").fetchone()[0]
        total_library = conn.execute("SELECT COUNT(*) FROM vocab_items").fetchone()[0]
        return {
            "items": [dict(r) for r in rows],
            "total_matched": total_matched,
            "total_library": total_library,
            "topics": topics,
            "topic_stats": topic_stats,
            "day_stats": day_stats,
            "due_count": due_count,
            "saved_count": saved_count,
        }
    finally:
        conn.close()


@app.post("/api/vocab/save-day/{day}")
def save_vocab_day(day: int) -> dict[str, Any]:
    if day < 1 or day > 120:
        raise HTTPException(status_code=400, detail="Ngày học phải từ 1 đến 120")
    conn = get_connection()
    try:
        cur = conn.execute(
            "UPDATE vocab_items SET is_saved = 1 WHERE day_number = ?",
            (day,),
        )
        conn.commit()
        return {"day": day, "updated": cur.rowcount}
    finally:
        conn.close()


@app.post("/api/vocab")
def save_or_create_vocab(payload: VocabCreateRequest) -> dict[str, Any]:
    conn = get_connection()
    try:
        w = payload.word.strip()
        if not w:
            raise HTTPException(status_code=400, detail="Từ vựng không được để trống")
        existing = conn.execute("SELECT * FROM vocab_items WHERE LOWER(word) = LOWER(?)", (w,)).fetchone()
        if existing:
            conn.execute(
                """
                UPDATE vocab_items
                SET is_saved = ?,
                    ipa = CASE WHEN ? != '' THEN ? ELSE ipa END,
                    meaning_vi = CASE WHEN ? != '' THEN ? ELSE meaning_vi END,
                    example_en = CASE WHEN ? != '' THEN ? ELSE example_en END,
                    example_vi = CASE WHEN ? != '' THEN ? ELSE example_vi END
                WHERE id = ?
                """,
                (
                    payload.is_saved,
                    payload.ipa,
                    payload.ipa,
                    payload.meaning_vi,
                    payload.meaning_vi,
                    payload.example_en,
                    payload.example_en,
                    payload.example_vi,
                    payload.example_vi,
                    existing["id"],
                ),
            )
            conn.commit()
            updated = conn.execute("SELECT * FROM vocab_items WHERE id = ?", (existing["id"],)).fetchone()
            return dict(updated)

        vid = f"voc_{uuid.uuid4().hex[:10]}"
        now_iso = datetime.now(timezone.utc).isoformat()
        us_url = f"/api/audio/tts?text={w}&voice=US_F"
        uk_url = f"/api/audio/tts?text={w}&voice=UK_M"
        conn.execute(
            """
            INSERT INTO vocab_items (
                id, word, ipa, pos, meaning_vi, example_en, example_vi,
                topic, toeic_part, audio_us_url, audio_uk_url, is_saved,
                source_question_id, next_review_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vid,
                w,
                payload.ipa,
                payload.pos,
                payload.meaning_vi,
                payload.example_en,
                payload.example_vi,
                payload.topic,
                payload.toeic_part,
                us_url,
                uk_url,
                payload.is_saved,
                payload.source_question_id,
                now_iso,
            ),
        )
        conn.commit()
        created = conn.execute("SELECT * FROM vocab_items WHERE id = ?", (vid,)).fetchone()
        return dict(created)
    finally:
        conn.close()


@app.post("/api/vocab/{vocab_id}/toggle-save")
def toggle_save_vocab(vocab_id: str) -> dict[str, Any]:
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM vocab_items WHERE id = ?", (vocab_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Không tìm thấy từ vựng")
        new_val = 0 if row["is_saved"] == 1 else 1
        conn.execute("UPDATE vocab_items SET is_saved = ? WHERE id = ?", (new_val, vocab_id))
        conn.commit()
        updated = conn.execute("SELECT * FROM vocab_items WHERE id = ?", (vocab_id,)).fetchone()
        return dict(updated)
    finally:
        conn.close()


@app.post("/api/vocab/{vocab_id}/review")
def review_vocab(vocab_id: str, payload: VocabReviewRequest) -> dict[str, Any]:
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM vocab_items WHERE id = ?", (vocab_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Không tìm thấy từ vựng")
        nxt = sm2_schedule(
            quality=payload.quality,
            ease_factor=row["ease_factor"],
            interval_days=row["interval_days"],
            repetitions=row["repetitions"],
            lapses=row["lapses"],
        )
        conn.execute(
            """
            UPDATE vocab_items
            SET is_saved = 1,
                ease_factor = ?,
                interval_days = ?,
                repetitions = ?,
                lapses = ?,
                last_reviewed_at = ?,
                next_review_at = ?
            WHERE id = ?
            """,
            (
                nxt["ease_factor"],
                nxt["interval_days"],
                nxt["repetitions"],
                nxt["lapses"],
                nxt["last_reviewed_at"],
                nxt["next_review_at"],
                vocab_id,
            ),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM vocab_items WHERE id = ?", (vocab_id,)).fetchone()
        return dict(updated)
    finally:
        conn.close()


@app.delete("/api/vocab/{vocab_id}")
def delete_vocab(vocab_id: str) -> dict[str, Any]:
    conn = get_connection()
    try:
        conn.execute("DELETE FROM vocab_items WHERE id = ?", (vocab_id,))
        conn.commit()
        return {"deleted": vocab_id}
    finally:
        conn.close()


@app.get("/api/speaking/ipa")
def list_ipa_lessons() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM ipa_lessons ORDER BY id ASC").fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/api/speaking/prompts")
def list_speaking_prompts() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM speaking_prompts ORDER BY id ASC").fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/api/speaking/attempts")
def list_speaking_attempts() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT s.*, p.title AS prompt_title, p.question_range
            FROM speaking_attempts s
            JOIN speaking_prompts p ON p.id = s.prompt_id
            ORDER BY s.created_at DESC
            LIMIT 25
            """
        ).fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


@app.post("/api/speaking/evaluate")
async def evaluate_speaking(
    prompt_id: str = Form(...),
    audio: UploadFile = File(...),
) -> dict[str, Any]:
    conn = get_connection()
    try:
        prompt = conn.execute("SELECT * FROM speaking_prompts WHERE id = ?", (prompt_id,)).fetchone()
        if not prompt:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài luyện nói")
        prompt_d = row_to_dict(prompt)
        raw_bytes = await audio.read()
        if len(raw_bytes) < 200:
            raise HTTPException(status_code=400, detail="File ghi âm quá ngắn hoặc rỗng")

        ext = Path(audio.filename or "recording.webm").suffix or ".webm"
        rec_id = f"spk_{uuid.uuid4().hex[:12]}"
        rec_path = RECORDINGS_DIR / f"{rec_id}{ext}"
        rec_path.write_bytes(raw_bytes)

        result = evaluate_speaking_audio(
            audio_bytes=raw_bytes,
            source_ext=ext,
            target_text=prompt_d["sample_answer"],
            task_type=prompt_d["task_type"],
            key_phrases=prompt_d.get("key_phrases", []),
        )

        conn.execute(
            """
            INSERT INTO speaking_attempts (
                id, prompt_id, transcript_spoken, word_accuracy, wpm,
                estimated_ets_score, word_diff_json, feedback_vi, audio_recording_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rec_id,
                prompt_id,
                result["transcript_spoken"],
                result["word_accuracy"],
                result["wpm"],
                result["estimated_ets_score"],
                json.dumps(result["word_diff"], ensure_ascii=False),
                result["feedback_vi"],
                str(rec_path),
            ),
        )
        conn.commit()
        return {"id": rec_id, "prompt_id": prompt_id, **result}
    finally:
        conn.close()


def _check_keyword_hit(keyword: str, transcript_spoken: str) -> bool:
    kw = (keyword or "").strip().lower()
    sp = (transcript_spoken or "").strip().lower()
    if not kw or not sp:
        return False
    clean_sp = re.sub(r"[^a-z0-9'\s]", " ", sp)
    clean_kw = re.sub(r"[^a-z0-9'\s]", " ", kw)
    if clean_kw and clean_kw in clean_sp:
        return True
    stop = {"a", "an", "the", "to", "be", "in", "on", "at", "of", "for", "up", "out", "it", "something", "someone", "one's"}
    kw_tokens = [t for t in clean_kw.split() if t and t not in stop]
    if not kw_tokens:
        kw_tokens = [t for t in clean_kw.split() if t]
    sp_tokens = set(clean_sp.split())
    if not kw_tokens:
        return False
    hits = sum(1 for t in kw_tokens if t in sp_tokens or any(st.startswith(t[:4]) for st in sp_tokens if len(t) >= 4))
    return (hits / len(kw_tokens)) >= 0.6


@app.get("/api/communication/topics")
def list_communication_topics(
    category: str = Query("all"),
    search: str = Query(""),
) -> dict[str, Any]:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM communication_topics ORDER BY order_index ASC"
        ).fetchall()
        phrase_rows = conn.execute(
            "SELECT topic_slug, keyword, meaning_vi, patterns_json FROM communication_phrases ORDER BY order_index ASC"
        ).fetchall()
        by_slug: dict[str, list[dict[str, Any]]] = {}
        total_patterns = 0
        for pr in phrase_rows:
            pats = json.loads(pr["patterns_json"] or "[]")
            total_patterns += len(pats)
            by_slug.setdefault(pr["topic_slug"], []).append(
                {
                    "keyword": pr["keyword"],
                    "meaning_vi": pr["meaning_vi"],
                    "pattern_count": len(pats),
                }
            )

        q = search.strip().lower()
        cat_filter = category.strip().lower()
        items: list[dict[str, Any]] = []
        life_count = 0
        it_count = 0
        for r in rows:
            d = dict(r)
            if d["category"] == "life":
                life_count += 1
            else:
                it_count += 1

            p_list = by_slug.get(d["slug"], [])
            if cat_filter in ("life", "it") and d["category"] != cat_filter:
                continue
            if q:
                haystack = " ".join(
                    [
                        d["title_vi"],
                        d["title_en"],
                        d["summary_vi"],
                        d["situation_vi"],
                        *[f"{p['keyword']} {p['meaning_vi']}" for p in p_list],
                    ]
                ).lower()
                if q not in haystack:
                    continue

            items.append(
                {
                    "slug": d["slug"],
                    "category": d["category"],
                    "category_label": "Cuộc Sống Hàng Ngày" if d["category"] == "life" else "Tiếng Anh IT & Tech",
                    "order_index": d["order_index"],
                    "title_vi": d["title_vi"],
                    "title_en": d["title_en"],
                    "level": d["level"],
                    "summary_vi": d["summary_vi"],
                    "situation_vi": d["situation_vi"],
                    "phrase_count": len(p_list),
                    "pattern_count": sum(p["pattern_count"] for p in p_list),
                    "sample_keywords": [p["keyword"] for p in p_list[:4]],
                }
            )

        return {
            "total": len(rows),
            "matched": len(items),
            "life_count": life_count,
            "it_count": it_count,
            "total_phrases": len(phrase_rows),
            "total_patterns": total_patterns,
            "items": items,
        }
    finally:
        conn.close()


@app.get("/api/communication/topics/{slug}")
def get_communication_topic_detail(slug: str) -> dict[str, Any]:
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM communication_topics WHERE slug = ?",
            (slug,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Không tìm thấy chủ đề giao tiếp")
        return _parse_comm_topic(conn, row, day=1)
    finally:
        conn.close()


@app.post("/api/communication/evaluate-reflex")
async def evaluate_communication_reflex(
    audio: UploadFile = File(...),
    target_text: str = Form(...),
    keyword: str = Form(""),
    mode: str = Form("reflex"),
) -> dict[str, Any]:
    raw_bytes = await audio.read()
    if len(raw_bytes) < 200:
        raise HTTPException(status_code=400, detail="File ghi âm quá ngắn hoặc rỗng")

    ext = Path(audio.filename or "reflex.webm").suffix or ".webm"
    result = evaluate_speaking_audio(
        audio_bytes=raw_bytes,
        source_ext=ext,
        target_text=target_text,
        task_type="shadowing",
        key_phrases=[keyword] if keyword else [],
    )
    kw_hit = _check_keyword_hit(keyword, result.get("transcript_spoken", "")) if keyword else True
    if not result.get("transcript_spoken"):
        reflex_tip = "Chưa nghe rõ giọng tiếng Anh. Hãy giữ micro gần miệng và nói rõ, dứt khoát cả câu."
    elif keyword and kw_hit and result["word_accuracy"] >= 70:
        reflex_tip = f"Tuyệt vời! Bạn đã bật trúng từ khóa '{keyword}' và phát âm rất tự nhiên ({result['word_accuracy']}%)."
    elif keyword and kw_hit:
        reflex_tip = f"Tốt! Bạn đã dùng trúng từ khóa '{keyword}' trong câu phản xạ. Nghe lại mẫu câu để nói mượt hơn."
    elif keyword and not kw_hit:
        reflex_tip = f"Bạn đã phản xạ được câu nói nhưng chưa nghe rõ từ khóa mục tiêu '{keyword}'. Hãy thử lồng '{keyword}' vào câu nhé!"
    else:
        reflex_tip = result["feedback_vi"]

    return {
        **result,
        "keyword": keyword,
        "keyword_hit": kw_hit,
        "mode": mode,
        "reflex_tip_vi": reflex_tip,
    }


@app.get("/api/syllabus")
def get_master_syllabus() -> dict[str, Any]:
    """Đề cương tổng hợp toàn bộ kiến thức 6 trụ cột chia theo chủ đề để dễ nắm & bấm luyện ngay."""
    conn = get_connection()
    try:
        from scripts.seed_syllabus_upgrade import CORE_VOCAB_TOPICS

        # 1. Giao tiếp 24 chủ đề (12 Cuộc sống + 12 IT)
        comm_rows = conn.execute(
            """
            SELECT t.slug, t.category, t.order_index, t.title_vi, t.title_en, t.level, t.summary_vi,
                   (SELECT COUNT(*) FROM communication_phrases p WHERE p.topic_slug = t.slug) AS phrase_count
            FROM communication_topics t
            ORDER BY t.order_index ASC
            """
        ).fetchall()
        comm_life = []
        comm_it = []
        total_comm_phrases = 0
        for r in comm_rows:
            d = dict(r)
            total_comm_phrases += d["phrase_count"]
            d["pattern_count"] = d["phrase_count"] * 3
            d["target_link"] = f"/communication?topic={d['slug']}"
            d["reflex_link"] = f"/communication?topic={d['slug']}&mode=reflex"
            d["dialogue_link"] = f"/communication?topic={d['slug']}&mode=dialogue"
            if d["category"] == "life":
                comm_life.append(d)
            else:
                comm_it.append(d)

        # 2. Ngữ pháp 12 chuyên đề
        gram_rows = conn.execute(
            """
            SELECT t.topic, t.order_index, t.summary_vi, t.formulas_json, t.traps_vi,
                   COUNT(q.id) AS question_count
            FROM grammar_theories t
            LEFT JOIN questions q ON q.grammar_topic = t.topic AND q.part IN (5, 6)
            GROUP BY t.topic
            ORDER BY t.order_index ASC
            """
        ).fetchall()
        grammar_items = []
        total_formulas = 0
        total_grammar_qs = 0
        for r in gram_rows:
            formulas = json.loads(r["formulas_json"] or "[]")
            total_formulas += len(formulas)
            total_grammar_qs += r["question_count"]
            grammar_items.append(
                {
                    "topic": r["topic"],
                    "order_index": r["order_index"],
                    "summary_vi": r["summary_vi"],
                    "traps_vi": r["traps_vi"],
                    "formula_count": len(formulas),
                    "question_count": r["question_count"],
                    "target_link": f"/grammar?topic={quote(r['topic'], safe='')}",
                }
            )

        # 3. Từ vựng 12 chủ đề cốt lõi
        meta_map = {m["topic"]: m for m in CORE_VOCAB_TOPICS}
        vocab_items = []
        total_vocab = 0
        for r in conn.execute(
            """
            SELECT topic,
                   COUNT(*) AS total_words,
                   SUM(CASE WHEN is_saved = 1 THEN 1 ELSE 0 END) AS saved_words
            FROM vocab_items
            GROUP BY topic
            ORDER BY total_words DESC, topic ASC
            """
        ).fetchall():
            total_vocab += r["total_words"]
            m = meta_map.get(r["topic"], {})
            vocab_items.append(
                {
                    "topic": r["topic"],
                    "title_vi": m.get("title_vi", r["topic"]),
                    "summary_vi": m.get("summary_vi", ""),
                    "total_words": r["total_words"],
                    "saved_words": r["saved_words"],
                    "target_link": f"/vocabulary?topic={quote(r['topic'], safe='')}&mode=topics",
                    "flashcard_link": f"/vocabulary?topic={quote(r['topic'], safe='')}&mode=flashcard",
                }
            )

        # 4. Luyện Nói (IPA 4 nhóm + Shadowing + 5 dạng ETS Speaking Q1-11 kèm khung trả lời mẫu)
        ipa_counts = {
            r["category"]: r["cnt"]
            for r in conn.execute("SELECT category, COUNT(*) AS cnt FROM ipa_lessons GROUP BY category").fetchall()
        }
        spk_counts = {
            r["task_type"]: r["cnt"]
            for r in conn.execute("SELECT task_type, COUNT(*) AS cnt FROM speaking_prompts GROUP BY task_type").fetchall()
        }
        speaking_outline = {
            "ipa_total": sum(ipa_counts.values()),
            "prompts_total": sum(spk_counts.values()),
            "ipa_groups": [
                {
                    "key": "vowel",
                    "title": "Nguyên âm đơn (Vowels)",
                    "count": ipa_counts.get("vowel", 0),
                    "tip_vi": "Phân biệt chuẩn độ dài /iː/ vs /ɪ/, /uː/ vs /ʊ/ để không nhầm từ khi nghe TOEIC Part 1–2.",
                    "target_link": "/speaking?tab=ipa&ipa=vowel",
                },
                {
                    "key": "diphthong",
                    "title": "Nguyên âm đôi (Diphthongs)",
                    "count": ipa_counts.get("diphthong", 0),
                    "tip_vi": "Lướt tròn khẩu hình /eɪ/, /aɪ/, /oʊ/ thay vì đọc cứng như tiếng Việt.",
                    "target_link": "/speaking?tab=ipa&ipa=diphthong",
                },
                {
                    "key": "consonant",
                    "title": "Phụ âm khó (Consonants)",
                    "count": ipa_counts.get("consonant", 0),
                    "tip_vi": "Bật rõ âm gió /θ/, /ð/, /ʃ/, /tʃ/ và âm cuối -s/-ed/-t/-d để AI & người bản xứ nghe rõ 100%.",
                    "target_link": "/speaking?tab=ipa&ipa=consonant",
                },
                {
                    "key": "minimal_pair",
                    "title": "Cặp âm dễ nhầm (Minimal Pairs)",
                    "count": ipa_counts.get("minimal_pair", 0),
                    "tip_vi": "Trị dứt điểm các cặp bẫy đồng âm (ship/sheep, work/walk, live/leave).",
                    "target_link": "/speaking?tab=ipa&ipa=minimal_pair",
                },
            ],
            "shadowing_count": spk_counts.get("shadowing", 0),
            "shadowing_link": "/speaking?tab=shadowing",
            "ets_tasks": [
                {
                    "task_type": "read_aloud",
                    "range": "Q1–Q2",
                    "title": "Đọc đoạn văn bản (Read a Text Aloud)",
                    "count": spk_counts.get("read_aloud", 0),
                    "timing": "45s chuẩn bị · 45s đọc",
                    "template_vi": "Ngắt nghỉ đúng dấu phẩy/chấm · Lên giọng ở liệt kê (A↗, B↗, and C↘) · Bật rõ âm cuối -s/-ed.",
                    "target_link": "/speaking?tab=toeic&type=read_aloud",
                },
                {
                    "task_type": "describe_picture",
                    "range": "Q3–Q4",
                    "title": "Mô tả bức ảnh (Describe a Picture)",
                    "count": spk_counts.get("describe_picture", 0),
                    "timing": "45s chuẩn bị · 30s nói",
                    "template_vi": "Khung 4 bước: (1) This picture shows... -> (2) In the foreground, [người] is V-ing... -> (3) In the background, there is... -> (4) Overall, the atmosphere looks...",
                    "target_link": "/speaking?tab=toeic&type=describe_picture",
                },
                {
                    "task_type": "respond_questions",
                    "range": "Q5–Q7",
                    "title": "Trả lời câu hỏi nhanh (Respond to Questions)",
                    "count": spk_counts.get("respond_questions", 0),
                    "timing": "3s chuẩn bị · 15s (Q5–6) / 30s (Q7)",
                    "template_vi": "Q5–6: Trả lời thẳng + 1 lý do ('because...'). Q7: 'There are two main reasons. First,... Second,...'",
                    "target_link": "/speaking?tab=toeic&type=respond_questions",
                },
                {
                    "task_type": "respond_info",
                    "range": "Q8–Q10",
                    "title": "Trả lời theo bảng lịch trình (Information Provided)",
                    "count": spk_counts.get("respond_info", 0),
                    "timing": "3s chuẩn bị · 15s (Q8–9) / 30s (Q10)",
                    "template_vi": "Q8: 'Sure! It takes place on [ngày] at [giờ]...' · Q9 (Đính chính): 'Actually, I'm afraid there has been a change...' · Q10: 'There are [số] sessions: First,... Second,...'",
                    "target_link": "/speaking?tab=toeic&type=respond_info",
                },
                {
                    "task_type": "express_opinion",
                    "range": "Q11",
                    "title": "Trình bày quan điểm (Express an Opinion)",
                    "count": spk_counts.get("express_opinion", 0),
                    "timing": "45s chuẩn bị · 60s nói",
                    "template_vi": "Khung O-R-E-O: Opinion ('I strongly believe...') -> Reason 1 + Example ('For example,...') -> Reason 2 -> Kết ('Therefore,...').",
                    "target_link": "/speaking?tab=toeic&type=express_opinion",
                },
            ],
        }

        # 5. Luyện Viết (3 phần ETS Q1-8 kèm khung mẫu câu chuẩn 200/200)
        wrt_counts = {
            int(r["part"]): r["cnt"]
            for r in conn.execute("SELECT part, COUNT(*) AS cnt FROM writing_prompts GROUP BY part").fetchall()
        }
        writing_outline = [
            {
                "part": 1,
                "range": "Q1–Q5",
                "title": "Đặt câu mô tả ảnh theo 2 từ khóa",
                "count": wrt_counts.get(1, 0),
                "min_words": "10–18 từ/câu",
                "template_vi": "Công thức chuẩn 3/3: [Chủ ngữ cụ thể] + is/are V-ing + [Tân ngữ chứa từ khóa] + [Cụm nơi chốn/trạng từ]. Luôn chia thì và số ít/nhiều chuẩn.",
                "target_link": "/writing?part=1",
            },
            {
                "part": 2,
                "range": "Q6–Q7",
                "title": "Viết Email công sở & IT chuyên nghiệp",
                "count": wrt_counts.get(2, 0),
                "min_words": "75–120 từ (10 phút)",
                "template_vi": "Khung 4 đoạn: Dear Mr./Ms. X, -> Cảm ơn / Xin lỗi -> Trả lời lần lượt đủ 2–3 ý yêu cầu -> Chốt hành động ('Please let me know if...') + Best regards.",
                "target_link": "/writing?part=2",
            },
            {
                "part": 3,
                "range": "Q8",
                "title": "Viết Bài Luận Quan Điểm (Opinion Essay)",
                "count": wrt_counts.get(3, 0),
                "min_words": "250–300 từ (30 phút)",
                "template_vi": "Khung 4–5 đoạn 5/5: Mở bài nêu lập trường -> Thân bài 1 (First + Ví dụ thực tế) -> Thân bài 2 (Second + Phân tích) -> Nhượng bộ (Admittedly,... However,...) -> Kết bài (In conclusion,...).",
                "target_link": "/writing?part=3",
            },
        ]

        # 6. Đề Cương Chiến Thuật Luyện Đề TOEIC Part 1–7
        exam_total = conn.execute("SELECT COUNT(*) FROM exams").fetchone()[0]
        q_total = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        toeic_parts = [
            {
                "part": "Part 1",
                "name": "Mô tả tranh (6 câu)",
                "skill": "Listening",
                "tactic_vi": "Soi nhanh Nhân vật (hành động V-ing) vs Đồ vật (bị động is being V3 / is V3). Tránh bẫy từ đồng âm.",
                "target_link": "/practice?type=listening_drill",
            },
            {
                "part": "Part 2",
                "name": "Hỏi – Đáp nhanh (25 câu)",
                "skill": "Listening",
                "tactic_vi": "Bắt cực chặt 2 chữ đầu (Who/Where/When/Why/How). Cẩn thận bẫy câu trả lời gián tiếp ('I haven't checked yet', 'Ask Lisa') xuất hiện dày ở ETS 2026.",
                "target_link": "/practice?type=listening_drill",
            },
            {
                "part": "Part 3",
                "name": "Hội thoại 2–3 người (39 câu)",
                "skill": "Listening",
                "tactic_vi": "Đọc trước 3 câu hỏi trước khi băng chạy. Bắt ý người nói (man/woman), câu hỏi hàm ý (What does X mean when...) và bảng biểu.",
                "target_link": "/practice?type=listening_drill",
            },
            {
                "part": "Part 4",
                "name": "Bài nói ngắn / Thông báo (30 câu)",
                "skill": "Listening",
                "tactic_vi": "Xác định ngay ngữ cảnh (thư thoại, sân bay, họp nội bộ) ở 2 câu đầu, chú ý các từ chuyển hướng 'However / Actually / Instead' chứa đáp án.",
                "target_link": "/practice?type=listening_drill",
            },
            {
                "part": "Part 5",
                "name": "Điền từ vào câu (30 câu · tối đa 10p)",
                "skill": "Reading",
                "tactic_vi": "Nhìn 4 đáp án trước: cùng gốc từ -> chọn từ loại trong 10 giây; khác nghĩa -> đọc cụm từ đi kèm (collocation) & ngữ cảnh.",
                "target_link": "/grammar",
            },
            {
                "part": "Part 6",
                "name": "Điền từ & điền câu vào đoạn văn (16 câu · 8p)",
                "skill": "Reading",
                "tactic_vi": "Với câu điền cả mệnh đề, đọc kỹ câu ngay trước & ngay sau chỗ trống để bắt đại từ thay thế (this, these, however, therefore).",
                "target_link": "/practice?type=reading_grammar",
            },
            {
                "part": "Part 7",
                "name": "Đọc hiểu đơn/đôi/ba & Chat Threads (54 câu · 55p)",
                "skill": "Reading",
                "tactic_vi": "Đọc câu hỏi trước, tìm từ khóa paraphrase trong bài (không khớp nguyên chữ). Luôn đối chiếu chéo 2–3 văn bản ở 15 câu cuối.",
                "target_link": "/practice?type=reading_grammar",
            },
        ]

        return {
            "summary": {
                "comm_topics": len(comm_life) + len(comm_it),
                "comm_phrases": total_comm_phrases,
                "comm_patterns": total_comm_phrases * 3,
                "grammar_topics": len(grammar_items),
                "grammar_formulas": total_formulas,
                "grammar_questions": total_grammar_qs,
                "vocab_topics": len(vocab_items),
                "vocab_total": total_vocab,
                "ipa_total": speaking_outline["ipa_total"],
                "speaking_total": speaking_outline["prompts_total"],
                "writing_total": sum(wrt_counts.values()),
                "exams_total": exam_total,
                "questions_total": q_total,
            },
            "communication": {"life": comm_life, "it": comm_it},
            "grammar": grammar_items,
            "vocabulary": vocab_items,
            "speaking": speaking_outline,
            "writing": writing_outline,
            "toeic_parts": toeic_parts,
        }
    finally:
        conn.close()


@app.get("/api/roadmap")
def get_roadmap() -> dict[str, Any]:
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM roadmap_items ORDER BY week_number ASC, day_number ASC"
        ).fetchall()
        items = [dict(r) for r in rows]
        total = len(items)
        completed = sum(1 for i in items if i["is_completed"] == 1)
        return {
            "items": items,
            "total": total,
            "completed": completed,
            "percent": round((completed / total) * 100) if total else 0,
        }
    finally:
        conn.close()


@app.post("/api/roadmap/{item_id}/toggle")
def toggle_roadmap_item(item_id: str) -> dict[str, Any]:
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM roadmap_items WHERE id = ?", (item_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Không tìm thấy chặng lộ trình")
        new_val = 0 if row["is_completed"] == 1 else 1
        done_at = datetime.now(timezone.utc).isoformat() if new_val == 1 else ""
        conn.execute(
            "UPDATE roadmap_items SET is_completed = ?, completed_at = ? WHERE id = ?",
            (new_val, done_at, item_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM roadmap_items WHERE id = ?", (item_id,)).fetchone()
        return dict(updated)
    finally:
        conn.close()


@app.get("/api/crawler/sources")
def list_crawler_sources() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM agent_reach_sources ORDER BY harvested_at DESC").fetchall()
        return [row_to_dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/api/crawler/health")
def crawler_health() -> dict[str, Any]:
    return get_channels_health()


@app.post("/api/crawler/harvest")
def crawler_harvest(payload: HarvestRequest) -> dict[str, Any]:
    items = harvest_study_resources(query=payload.query, channel=payload.channel, limit=payload.limit)
    conn = get_connection()
    try:
        for item in items:
            conn.execute(
                """
                INSERT OR REPLACE INTO agent_reach_sources (
                    id, channel, title, url, topic, summary_vi, extracted_notes_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["id"],
                    item["channel"],
                    item["title"],
                    item["url"],
                    item["topic"],
                    item["summary_vi"],
                    json.dumps(item["extracted_notes"], ensure_ascii=False),
                ),
            )
        conn.commit()
        return {"inserted": len(items), "items": items}
    finally:
        conn.close()


@app.post("/api/crawler/read-url")
def crawler_read_url(payload: ReadUrlRequest) -> dict[str, Any]:
    return read_url_content(payload.url)


@app.get("/api/export/bundle")
def export_local_and_firebase_bundle() -> dict[str, Any]:
    """Xuất toàn bộ dữ liệu học tập cục bộ dưới dạng JSON chuẩn collection (sẵn sàng nạp vào Firebase Firestore hoặc sao lưu offline)."""
    conn = get_connection()
    try:
        return {
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "format": "aevum-toeic650-firestore-v1",
            "collections": {
                "vocab_items": [dict(r) for r in conn.execute("SELECT * FROM vocab_items WHERE is_saved = 1").fetchall()],
                "test_attempts": [row_to_dict(r) for r in conn.execute("SELECT * FROM test_attempts").fetchall()],
                "roadmap_items": [dict(r) for r in conn.execute("SELECT * FROM roadmap_items").fetchall()],
                "speaking_attempts": [row_to_dict(r) for r in conn.execute("SELECT * FROM speaking_attempts").fetchall()],
                "agent_reach_sources": [row_to_dict(r) for r in conn.execute("SELECT * FROM agent_reach_sources").fetchall()],
            },
        }
    finally:
        conn.close()


@app.post("/api/import/bundle")
def import_bundle(bundle: dict[str, Any]) -> dict[str, int]:
    """Khôi phục dữ liệu từ file JSON backup hoặc từ Firebase export về SQLite local."""
    cols = bundle.get("collections") or {}
    conn = get_connection()
    restored = {"vocab_items": 0, "roadmap_items": 0}
    try:
        for v in cols.get("vocab_items", []):
            if not v.get("word") or not v.get("meaning_vi"):
                continue
            conn.execute(
                """
                INSERT OR REPLACE INTO vocab_items (
                    id, word, ipa, pos, meaning_vi, example_en, example_vi,
                    topic, toeic_part, audio_us_url, audio_uk_url, is_saved,
                    ease_factor, interval_days, repetitions, lapses, next_review_at, last_reviewed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    v.get("id") or f"voc_{uuid.uuid4().hex[:8]}",
                    v["word"],
                    v.get("ipa", ""),
                    v.get("pos", "n"),
                    v["meaning_vi"],
                    v.get("example_en", ""),
                    v.get("example_vi", ""),
                    v.get("topic", "Imported"),
                    v.get("toeic_part", 5),
                    v.get("audio_us_url") or f"/api/audio/tts?text={v['word']}&voice=US_F",
                    v.get("audio_uk_url") or f"/api/audio/tts?text={v['word']}&voice=UK_M",
                    v.get("is_saved", 1),
                    v.get("ease_factor", 2.5),
                    v.get("interval_days", 0),
                    v.get("repetitions", 0),
                    v.get("lapses", 0),
                    v.get("next_review_at") or datetime.now(timezone.utc).isoformat(),
                    v.get("last_reviewed_at", ""),
                ),
            )
            restored["vocab_items"] += 1

        for rm in cols.get("roadmap_items", []):
            if rm.get("id"):
                conn.execute(
                    "UPDATE roadmap_items SET is_completed = ?, completed_at = ? WHERE id = ?",
                    (int(rm.get("is_completed", 0)), rm.get("completed_at", ""), rm["id"]),
                )
                restored["roadmap_items"] += 1
        conn.commit()
        return restored
    finally:
        conn.close()


def _mask_password(pw: str) -> str:
    if not pw:
        return ""
    if len(pw) <= 4:
        return "•" * len(pw)
    return ("•" * (len(pw) - 4)) + pw[-4:]


def _sanitize_settings(row: dict[str, Any]) -> dict[str, Any]:
    pw = str(row.get("smtp_password") or "")
    out = dict(row)
    out.pop("smtp_password", None)
    out["has_password"] = bool(pw)
    out["smtp_password_masked"] = _mask_password(pw)
    out["enabled"] = bool(out.get("enabled"))
    out["morning_enabled"] = bool(out.get("morning_enabled", 1))
    out["noon_enabled"] = bool(out.get("noon_enabled", 1))
    out["afternoon_enabled"] = bool(out.get("afternoon_enabled", 1))
    out["evening_enabled"] = bool(out.get("evening_enabled", 1))
    out["attach_audio"] = bool(out.get("attach_audio", 1))
    out["study_day"] = compute_study_day(out.get("start_date"))
    out["vn_time"] = vn_now().strftime("%H:%M")
    out["vn_date"] = vn_now().strftime("%Y-%m-%d")
    return out


@app.get("/api/today")
def get_today_plan(day: int | None = Query(None, ge=1, le=120)) -> dict[str, Any]:
    """Kế hoạch học tập luân phiên 60 ngày: Vào là học luôn (Từ vựng, Nghe, Ngữ pháp, Đề thi 15h)."""
    conn = get_connection()
    try:
        plan = build_daily_study_plan(conn, day_override=day)
        plan.pop("daily_listening_audio_file", None)
        return plan
    finally:
        conn.close()


@app.get("/api/reminders/settings")
def get_reminder_settings() -> dict[str, Any]:
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM reminder_settings WHERE id = 1").fetchone()
        if not row:
            raise HTTPException(status_code=500, detail="Thiếu bảng cấu hình reminder_settings")
        logs = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM reminder_logs ORDER BY created_at DESC LIMIT 20"
            ).fetchall()
        ]
        return {
            "settings": _sanitize_settings(dict(row)),
            "logs": logs,
        }
    finally:
        conn.close()


@app.put("/api/reminders/settings")
def update_reminder_settings(payload: ReminderSettingsUpdate) -> dict[str, Any]:
    conn = get_connection()
    try:
        existing = conn.execute("SELECT * FROM reminder_settings WHERE id = 1").fetchone()
        old_pw = existing["smtp_password"] if existing else ""
        old_start = existing["start_date"] if existing else vn_now().strftime("%Y-%m-%d")

        new_pw = payload.smtp_password.strip() if payload.smtp_password.strip() else old_pw
        start_d = payload.start_date.strip()[:10] if payload.start_date.strip() else old_start
        now_iso = datetime.now(timezone.utc).isoformat()

        conn.execute(
            """
            UPDATE reminder_settings
            SET enabled = ?,
                recipient_email = ?,
                smtp_host = ?,
                smtp_port = ?,
                smtp_user = ?,
                smtp_password = ?,
                public_app_url = ?,
                start_date = ?,
                morning_time = ?,
                morning_enabled = ?,
                noon_time = ?,
                noon_enabled = ?,
                afternoon_time = ?,
                afternoon_enabled = ?,
                evening_time = ?,
                evening_enabled = ?,
                attach_audio = ?,
                updated_at = ?
            WHERE id = 1
            """,
            (
                1 if payload.enabled else 0,
                payload.recipient_email.strip(),
                payload.smtp_host.strip() or "smtp.gmail.com",
                int(payload.smtp_port),
                payload.smtp_user.strip(),
                new_pw,
                (payload.public_app_url.strip() or "http://127.0.0.1:3020").rstrip("/"),
                start_d,
                payload.morning_time.strip() or "07:00",
                1 if payload.morning_enabled else 0,
                payload.noon_time.strip() or "12:00",
                1 if payload.noon_enabled else 0,
                payload.afternoon_time.strip() or "15:00",
                1 if payload.afternoon_enabled else 0,
                payload.evening_time.strip() or "22:00",
                1 if payload.evening_enabled else 0,
                1 if payload.attach_audio else 0,
                now_iso,
            ),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM reminder_settings WHERE id = 1").fetchone()
        return {"settings": _sanitize_settings(dict(updated))}
    finally:
        conn.close()


@app.get("/api/reminders/preview")
def preview_reminder_email(
    slot: str = Query("morning"),
    day: int | None = Query(None, ge=1, le=120),
) -> dict[str, Any]:
    conn = get_connection()
    try:
        rendered = render_reminder_email(conn, slot=slot, day_override=day)
        return {
            "slot": rendered["slot"],
            "study_day": rendered["study_day"],
            "focus_type": rendered["focus_type"],
            "subject": rendered["subject"],
            "html": rendered["html"],
            "has_audio_attachment": bool(rendered.get("audio_file_path")),
        }
    finally:
        conn.close()


@app.post("/api/reminders/send-test")
async def send_test_reminder(payload: ReminderTestRequest) -> dict[str, Any]:
    def _run() -> dict[str, Any]:
        conn = get_connection()
        try:
            return send_and_log_reminder(
                conn,
                slot=payload.slot,
                day_override=payload.day,
                to_email_override=payload.to_email,
            )
        finally:
            conn.close()

    return await asyncio.to_thread(_run)


@app.post("/api/reminders/tick")
async def cron_tick_reminders(authorization: str = Header(default="")) -> dict[str, Any]:
    """Webhook hỗ trợ Vercel Cron hoặc bộ hẹn giờ ngoài kích hoạt kiểm tra gửi mail đến hạn."""
    expected = os.environ.get("TOEIC_CRON_SECRET", "").strip()
    if expected and authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Sai Cron Secret")

    def _run() -> list[dict[str, Any]]:
        conn = get_connection()
        try:
            return run_due_reminders_once(conn)
        finally:
            conn.close()

    sent = await asyncio.to_thread(_run)
    return {"checked_at_vn": vn_now().isoformat(), "triggered": len(sent), "results": sent}


@app.get("/api/writing/prompts")
def list_writing_prompts(part: int = Query(0, ge=0, le=3)) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        if part > 0:
            rows = conn.execute(
                "SELECT * FROM writing_prompts WHERE part = ? ORDER BY id ASC",
                (part,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM writing_prompts ORDER BY part ASC, id ASC"
            ).fetchall()
        return [row_to_dict(r) for r in rows if r]
    finally:
        conn.close()


@app.get("/api/writing/attempts")
def list_writing_attempts() -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT a.*, p.title AS prompt_title, p.question_range, p.part
            FROM writing_attempts a
            JOIN writing_prompts p ON p.id = a.prompt_id
            ORDER BY a.created_at DESC
            LIMIT 25
            """
        ).fetchall()
        return [row_to_dict(r) for r in rows if r]
    finally:
        conn.close()


@app.post("/api/writing/evaluate")
def evaluate_writing(payload: WritingEvaluateRequest) -> dict[str, Any]:
    conn = get_connection()
    try:
        prompt = conn.execute(
            "SELECT * FROM writing_prompts WHERE id = ?",
            (payload.prompt_id,),
        ).fetchone()
        if not prompt:
            raise HTTPException(status_code=404, detail="Không tìm thấy đề luyện viết")
        prompt_d = row_to_dict(prompt)
        res = evaluate_writing_submission(
            part=int(prompt_d["part"]),
            submitted_text=payload.submitted_text,
            keywords=prompt_d.get("keywords", []),
            min_words=int(prompt_d.get("min_words", 12)),
            sample_answer=prompt_d.get("sample_answer", ""),
        )
        att_id = f"wrt_{uuid.uuid4().hex[:12]}"
        conn.execute(
            """
            INSERT INTO writing_attempts (
                id, prompt_id, submitted_text, word_count, keyword_hits_json,
                grammar_score, vocab_score, task_score, estimated_raw_score,
                max_raw_score, estimated_ets_score, feedback_vi, suggestions_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                att_id,
                payload.prompt_id,
                payload.submitted_text.strip(),
                res["word_count"],
                json.dumps(res["keyword_hits"], ensure_ascii=False),
                res["grammar_score"],
                res["vocab_score"],
                res["task_score"],
                res["estimated_raw_score"],
                res["max_raw_score"],
                res["estimated_ets_score"],
                res["feedback_vi"],
                json.dumps(res["suggestions"], ensure_ascii=False),
            ),
        )
        conn.commit()
        return {"id": att_id, "prompt_id": payload.prompt_id, **res}
    finally:
        conn.close()
