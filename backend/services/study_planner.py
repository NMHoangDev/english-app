from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

from db.database import AUDIO_DIR, row_to_dict

VN_TZ = timezone(timedelta(hours=7))


def vn_now() -> datetime:
    return datetime.now(VN_TZ)


def compute_study_day(start_date_str: str | None) -> int:
    today_date = vn_now().date()
    if not start_date_str:
        return 1
    try:
        start_d = datetime.strptime(start_date_str.strip()[:10], "%Y-%m-%d").date()
        delta = (today_date - start_d).days + 1
        return max(1, min(120, delta))
    except ValueError:
        return 1


def classify_phase(day_number: int) -> str:
    if day_number <= 30:
        return "Giai đoạn 1 (N1–30): Nền Tảng IPA, Ngữ Pháp & Nghe Cơ Bản (500→620)"
    if day_number <= 60:
        return "Giai đoạn 2 (N31–60): Bứt Tốc Part 3–4, Đọc Hiểu & Email (620→700)"
    if day_number <= 90:
        return "Giai đoạn 3 (N61–90): Thực Chiến 2026 & Từ Vựng C1 (700→770)"
    return "Giai đoạn 4 (N91–120): Tổng Lực 200 Đề Chốt > 750–850+"


FULL_TEST_DAYS = {14, 28, 42, 56, 70, 84, 95, 100, 105, 110, 114, 117, 119, 120}


def classify_day_focus(day_number: int) -> dict[str, str]:
    day = max(1, min(120, int(day_number)))
    if day in FULL_TEST_DAYS or day % 7 == 0:
        return {
            "focus_type": "review_mock",
            "short_label": "Tổng ôn & Thi",
            "focus_title": "Tổng Ôn & Thi Thử Chuẩn ETS 2026 (> 750)",
            "focus_subtitle": "Đồng bộ 4 ca quanh trọng tâm kiểm tra sức bền 4 kỹ năng & rà soát lỗi sai",
            "listening_goal_note": "Luyện sức bền nghe liên tục giống phòng thi thật (bắt từ khóa & loại trừ bẫy).",
        }

    # Xoay vòng đều 3 trụ cột (loại trừ các ngày tổng ôn/full test để không bỏ sót trụ cột nào)
    non_review_index = (day - 1) - sum(1 for x in range(1, day) if x in FULL_TEST_DAYS or x % 7 == 0)
    cycle = non_review_index % 3
    if cycle == 0:
        return {
            "focus_type": "vocab_listen",
            "short_label": "Từ vựng & Nghe",
            "focus_title": "Nạp Từ Vựng + Nghe Nền Tảng & Viết Câu",
            "focus_subtitle": "Sáng nạp từ & nghe mẫu -> Trưa Audio Chọn Từ -> Chiều 15h–17h bộ đề tích hợp & Viết -> Tối chốt thẻ",
            "listening_goal_note": "Nghe rõ âm tiết, nối âm & phân biệt từ đồng âm Part 1–2 ngay trong ngữ cảnh công sở.",
        }
    if cycle == 1:
        return {
            "focus_type": "listening_immersion",
            "short_label": "Nghe Sâu & Nói",
            "focus_title": "Luyện Nghe Sâu 2026 & Nói AI (Shadowing Q1–11)",
            "focus_subtitle": "Đồng bộ nghe tốc độ bản xứ US/UK/AU/CA + nhại giọng & chấm phát âm Whisper cả ngày",
            "listening_goal_note": "Làm quen nối âm, bẫy trả lời gián tiếp Part 2 và hội thoại 3 người Part 3 để vững > 750.",
        }
    return {
        "focus_type": "grammar_reading",
        "short_label": "Ngữ pháp, Đọc & Viết",
        "focus_title": "Ngữ Pháp Thực Chiến + Đọc 750+ & Viết Email/Luận",
        "focus_subtitle": "Sáng học công thức -> Trưa ôn ví dụ -> Chiều 15h–17h giải Reading & viết bài dùng đúng cấu trúc",
        "listening_goal_note": "Nghe câu ví dụ ngữ pháp tốc độ tự nhiên giúp ghi nhớ cấu trúc bằng cả tai lẫn mắt.",
    }


def resolve_audio_file(audio_url: str) -> Path | None:
    if not audio_url or not audio_url.startswith("/media/audio/"):
        return None
    rel = audio_url.replace("/media/audio/", "", 1).lstrip("/")
    p = AUDIO_DIR / rel
    return p if p.exists() and p.is_file() else None


def get_120_day_calendar(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    counts = {
        r["day_number"]: r["cnt"]
        for r in conn.execute(
            "SELECT day_number, COUNT(*) AS cnt FROM vocab_items GROUP BY day_number"
        ).fetchall()
    }
    days: list[dict[str, Any]] = []
    for d in range(1, 121):
        meta = classify_day_focus(d)
        days.append(
            {
                "day": d,
                "focus_type": meta["focus_type"],
                "short_label": meta["short_label"],
                "title": meta["focus_title"],
                "vocab_count": counts.get(d, 0),
            }
        )
    return days


def build_daily_study_plan(
    conn: sqlite3.Connection,
    day_override: int | None = None,
) -> dict[str, Any]:
    settings_row = conn.execute("SELECT * FROM reminder_settings WHERE id = 1").fetchone()
    settings = dict(settings_row) if settings_row else {}
    computed_day = compute_study_day(settings.get("start_date"))
    day = max(1, min(120, int(day_override))) if day_override is not None else computed_day
    focus = classify_day_focus(day)
    phase_name = classify_phase(day)

    # 1. Từ vựng mới hôm nay (Ngày N)
    today_vocab = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM vocab_items WHERE day_number = ? ORDER BY id ASC",
            (day,),
        ).fetchall()
    ]

    # 2. Từ vựng ôn tập hôm qua (Ngày N-1 + từ đã lưu đến hạn SM-2)
    yesterday_vocab: list[dict[str, Any]] = []
    seen_words: set[str] = set()
    if day > 1:
        y_rows = conn.execute(
            "SELECT * FROM vocab_items WHERE day_number = ? ORDER BY id ASC",
            (day - 1,),
        ).fetchall()
        for r in y_rows:
            d = dict(r)
            seen_words.add(d["word"])
            yesterday_vocab.append(d)

    now_iso = datetime.now(timezone.utc).isoformat()
    due_rows = conn.execute(
        """
        SELECT * FROM vocab_items
        WHERE is_saved = 1 AND next_review_at <= ?
        ORDER BY next_review_at ASC
        LIMIT 8
        """,
        (now_iso,),
    ).fetchall()
    for r in due_rows:
        d = dict(r)
        if d["word"] not in seen_words and d.get("day_number") != day:
            seen_words.add(d["word"])
            yesterday_vocab.append(d)

    # 3. Đoạn Audio Luyện Nghe Mỗi Ngày (Part 1-4 có file MP3 thật)
    listen_rows = conn.execute(
        """
        SELECT * FROM questions
        WHERE part IN (1, 2, 3, 4) AND length(audio_url) > 0
        ORDER BY part ASC, id ASC
        """
    ).fetchall()
    daily_listening: dict[str, Any] | None = None
    daily_listening_path: Path | None = None
    if listen_rows:
        chosen_row = listen_rows[(day - 1) % len(listen_rows)]
        daily_listening = row_to_dict(chosen_row)
        if daily_listening:
            p = resolve_audio_file(daily_listening.get("audio_url", ""))
            daily_listening_path = p

    # 4. Audio Nghe Chọn Từ nhanh cho buổi trưa (Part 0)
    wp_rows = conn.execute(
        """
        SELECT * FROM questions
        WHERE part = 0 AND length(audio_url) > 0
        ORDER BY question_number ASC
        """
    ).fetchall()
    quick_word_pick = row_to_dict(wp_rows[(day - 1) % len(wp_rows)]) if wp_rows else None

    # 5. Chuyên đề Ngữ pháp trong ngày + 3 câu hỏi ôn tập buổi tối
    theory_rows = conn.execute(
        "SELECT * FROM grammar_theories ORDER BY order_index ASC"
    ).fetchall()
    daily_grammar_theory: dict[str, Any] | None = None
    daily_grammar_questions: list[dict[str, Any]] = []
    if theory_rows:
        t_row = theory_rows[(day - 1) % len(theory_rows)]
        daily_grammar_theory = row_to_dict(t_row)
        if daily_grammar_theory:
            topic_name = daily_grammar_theory["topic"]
            total_g = conn.execute(
                "SELECT COUNT(*) FROM questions WHERE exam_id = 'toeic_grammar_bank' AND grammar_topic = ?",
                (topic_name,),
            ).fetchone()[0]
            offset = ((day - 1) // len(theory_rows) * 3) % max(1, total_g)
            gq_rows = conn.execute(
                """
                SELECT * FROM questions
                WHERE exam_id = 'toeic_grammar_bank' AND grammar_topic = ?
                ORDER BY question_number ASC
                LIMIT 3 OFFSET ?
                """,
                (topic_name, offset),
            ).fetchall()
            daily_grammar_questions = [row_to_dict(r) for r in gq_rows if r]

    # 6. Bài luyện nói / Shadowing & Bài luyện Viết ETS Q1-8 luân phiên
    spk_rows = conn.execute("SELECT * FROM speaking_prompts ORDER BY id ASC").fetchall()
    daily_speaking = row_to_dict(spk_rows[(day - 1) % len(spk_rows)]) if spk_rows else None

    wrt_rows = conn.execute("SELECT * FROM writing_prompts ORDER BY part ASC, id ASC").fetchall()
    daily_writing = row_to_dict(wrt_rows[(day - 1) % len(wrt_rows)]) if wrt_rows else None

    # 7. Nhiệm vụ 15:00–17:00 Chiều (120 PHÚT — ĐỦ 4 KỸ NĂNG NGHE · NÓI · ĐỌC · VIẾT, MỤC TIÊU > 750)
    topic_query = (daily_grammar_theory or {}).get("topic", "")
    encoded_topic = quote(topic_query, safe="")
    grammar_link = f"/grammar?topic={encoded_topic}" if encoded_topic else "/grammar"

    if focus["focus_type"] == "review_mock":
        if day in FULL_TEST_DAYS:
            sorted_fulls = sorted(FULL_TEST_DAYS)
            full_idx = min(20, sorted_fulls.index(day) + 1)
            exam_id = f"toeic_full_{full_idx:02d}"
            afternoon_mission = {
                "title": f"Thi Thử Full Test 2026 #{full_idx:02d} (200 Câu · Mục tiêu 750+)",
                "subtitle": "15:00–17:00 (120p): Thi bấm giờ chuẩn phòng thi ETS 45p Nghe + 75p Đọc",
                "est_minutes": 120,
                "target_link": f"/practice/{exam_id}?mode=exam",
                "badge": "Full Test 200Q",
            }
            afternoon_blocks = [
                {"time": "15:00–15:45", "duration_min": 45, "skill": "Nghe", "title": "Listening 100 câu (Part 1–4 2026)", "target_link": f"/practice/{exam_id}?mode=exam"},
                {"time": "15:45–17:00", "duration_min": 75, "skill": "Đọc", "title": "Reading 100 câu (Part 5–7 tốc độ 750+)", "target_link": f"/practice/{exam_id}?mode=exam"},
            ]
        else:
            mini_idx = min(35, max(1, (day // 7) * 4))
            exam_id = f"toeic_mini_{mini_idx:02d}"
            afternoon_mission = {
                "title": f"Tổng Ôn Tuần: Mini Test #{mini_idx:02d} (50Q) + Viết & Nói ETS",
                "subtitle": "15:00–17:00 (120p): Mini Test 50Q -> Chữa lỗi -> Thực hành Viết Q6–8 & Nói AI",
                "est_minutes": 120,
                "target_link": f"/practice/{exam_id}?mode=exam",
                "badge": "Tổng Ôn 4 Kỹ Năng",
            }
            afternoon_blocks = [
                {"time": "15:00–15:40", "duration_min": 40, "skill": "Nghe & Đọc", "title": f"Mini Test 50 câu #{mini_idx:02d}", "target_link": f"/practice/{exam_id}?mode=exam"},
                {"time": "15:40–16:20", "duration_min": 40, "skill": "Viết", "title": (daily_writing or {}).get("title") or "Viết Email/Luận ETS Q6–8", "target_link": "/writing"},
                {"time": "16:20–17:00", "duration_min": 40, "skill": "Nói", "title": (daily_speaking or {}).get("title") or "Speaking Q1–11 AI Whisper", "target_link": "/speaking"},
            ]
    elif focus["focus_type"] == "vocab_listen":
        wp_idx = ((day - 1) % 35) + 1
        mix_idx = ((day - 1) % 20) + 1
        exam_id = f"toeic_word_pick_{wp_idx:02d}"
        afternoon_mission = {
            "title": f"Chiều 15h–17h: Audio Chọn Từ #{wp_idx:02d} + Bộ Tích Hợp #{mix_idx:02d} + Viết Câu",
            "subtitle": "120 phút khoa học: Bắt âm chuẩn (45p) -> Luyện đề 4 kỹ năng (40p) -> Luyện Viết Q1–8 (35p)",
            "est_minutes": 120,
            "target_link": f"/practice/{exam_id}?mode=practice",
            "badge": "4 Kỹ Năng 750+",
        }
        afternoon_blocks = [
            {"time": "15:00–15:45", "duration_min": 45, "skill": "Nghe", "title": f"Audio Nghe Chọn Từ #{wp_idx:02d}", "target_link": f"/practice/{exam_id}?mode=practice"},
            {"time": "15:45–16:25", "duration_min": 40, "skill": "Đọc & Nghe", "title": f"Bộ Đề Tích Hợp 2026 #{mix_idx:02d}", "target_link": f"/practice/toeic_4skill_{mix_idx:02d}?mode=practice"},
            {"time": "16:25–17:00", "duration_min": 35, "skill": "Viết", "title": (daily_writing or {}).get("title") or "Luyện Viết ETS 2026", "target_link": "/writing"},
        ]
    elif focus["focus_type"] == "listening_immersion":
        list_idx = ((day - 1) % 45) + 1
        exam_id = f"toeic_list_{list_idx:02d}"
        afternoon_mission = {
            "title": f"Chiều 15h–17h: Listening 2026 #{list_idx:02d} + Nói AI Q1–11 + Ngữ Pháp",
            "subtitle": "120 phút chuyên sâu: Nghe Part 1–4 2026 (45p) -> Nói & Shadowing Whisper (40p) -> Chữa Ngữ pháp (35p)",
            "est_minutes": 120,
            "target_link": f"/practice/{exam_id}?mode=practice",
            "badge": "Nghe & Nói 2026",
        }
        afternoon_blocks = [
            {"time": "15:00–15:45", "duration_min": 45, "skill": "Nghe", "title": f"Listening 2026 #{list_idx:02d} (Bẫy gián tiếp & 3 người)", "target_link": f"/practice/{exam_id}?mode=practice"},
            {"time": "15:45–16:25", "duration_min": 40, "skill": "Nói", "title": (daily_speaking or {}).get("title") or "Speaking Q1–11 AI Whisper", "target_link": "/speaking"},
            {"time": "16:25–17:00", "duration_min": 35, "skill": "Ngữ pháp", "title": topic_query or "Lý thuyết & Ngữ pháp bẫy 750+", "target_link": grammar_link},
        ]
    else:
        read_idx = ((day - 1) % 43) + 1
        exam_id = f"toeic_read_{read_idx:02d}"
        afternoon_mission = {
            "title": f"Chiều 15h–17h: Ngữ Pháp + Reading 750+ #{read_idx:02d} + Viết Email/Luận",
            "subtitle": "120 phút bứt tốc: Lý thuyết Ngữ pháp (30p) -> Đề Đọc 2026 (55p) -> Viết Email/Luận ETS (35p)",
            "est_minutes": 120,
            "target_link": f"/practice/{exam_id}?mode=practice",
            "badge": "Đọc & Viết 750+",
        }
        afternoon_blocks = [
            {"time": "15:00–15:30", "duration_min": 30, "skill": "Ngữ pháp", "title": f"Công thức & 20 câu: {topic_query or 'Trọng tâm'}", "target_link": grammar_link},
            {"time": "15:30–16:25", "duration_min": 55, "skill": "Đọc", "title": f"Reading 750+ #{read_idx:02d} (Part 6–7 2026)", "target_link": f"/practice/{exam_id}?mode=practice"},
            {"time": "16:25–17:00", "duration_min": 35, "skill": "Viết", "title": (daily_writing or {}).get("title") or "Viết ETS Q6–8", "target_link": "/writing"},
        ]

    morning_t = settings.get("morning_time") or "07:00"
    noon_t = settings.get("noon_time") or "12:00"
    afternoon_t = settings.get("afternoon_time") or "15:00"
    evening_t = settings.get("evening_time") or "22:00"

    timeline_slots = [
        {
            "slot": "morning",
            "time": f"{morning_t} (30p)",
            "title": f"Sáng 30p: {focus['short_label']} + Ôn hôm qua",
            "summary": f"15p: {len(yesterday_vocab)} từ ôn + {len(today_vocab)} từ mới · 15p: Nghe Audio ngày {day}",
        },
        {
            "slot": "noon",
            "time": f"{noon_t} (30p)",
            "title": "Trưa 30p: Flashcard + Nghe & Nói ngắn",
            "summary": "10p Flashcard 3D · 10p Audio Chọn Từ · 10p IPA/Shadowing",
        },
        {
            "slot": "afternoon",
            "time": f"{afternoon_t}–17:00 (2h)",
            "title": f"Chiều 2 tiếng: {afternoon_mission['badge']}",
            "summary": "120p: Giải đề kho 200 bộ 2026 + Chữa sâu + Nói/Viết ETS",
        },
        {
            "slot": "evening",
            "time": f"{evening_t} (30p)",
            "title": "Tối 30p: Chốt trước khi ngủ",
            "summary": "10p Flashcard Theta · 10p Công thức Ngữ pháp · 10p Nghe nhẹ",
        },
    ]

    return {
        "day_number": day,
        "total_days": 120,
        "active_day": computed_day,
        "date_vn": vn_now().strftime("%d/%m/%Y"),
        "target_score": 750,
        "phase_name": phase_name,
        **focus,
        "yesterday_vocab": yesterday_vocab,
        "today_vocab": today_vocab,
        "daily_listening": daily_listening,
        "daily_listening_audio_file": str(daily_listening_path) if daily_listening_path else "",
        "quick_word_pick": quick_word_pick,
        "daily_grammar_theory": daily_grammar_theory,
        "daily_grammar_questions": daily_grammar_questions,
        "daily_speaking": daily_speaking,
        "daily_writing": daily_writing,
        "afternoon_mission": afternoon_mission,
        "afternoon_blocks": afternoon_blocks,
        "timeline_slots": timeline_slots,
        "calendar": get_120_day_calendar(conn),
    }
