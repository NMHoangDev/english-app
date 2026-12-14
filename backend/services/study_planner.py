from __future__ import annotations

import json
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
        return "Giai đoạn 1 (N1–30): Nền Tảng Giao Tiếp & TOEIC 500→620"
    if day_number <= 60:
        return "Giai đoạn 2 (N31–60): Phản Xạ Cuộc Sống/IT & TOEIC 620→700"
    if day_number <= 90:
        return "Giai đoạn 3 (N61–90): Thực Chiến Giao Tiếp Sâu & TOEIC 700→770"
    return "Giai đoạn 4 (N91–120): Giao Tiếp Tự Tin & Tổng Lực TOEIC 770→850+"


FULL_TEST_DAYS = {14, 28, 42, 56, 70, 84, 95, 100, 105, 110, 114, 117, 119, 120}


def classify_day_focus(day_number: int) -> dict[str, str]:
    day = max(1, min(120, int(day_number)))
    comm_label = "Cuộc Sống" if day % 2 == 1 else "IT & Tech"
    if day in FULL_TEST_DAYS or day % 7 == 0:
        return {
            "focus_type": "review_mock",
            "short_label": f"{comm_label} + Thi TOEIC",
            "focus_title": f"Giao Tiếp {comm_label} (Sáng/Trưa/Tối) · Chiều 15h Thi Thử TOEIC 2026",
            "focus_subtitle": f"07h/12h/22h: Phản xạ Nghe–Nói {comm_label} · 15h–17h: Thi bấm giờ & Tổng ôn TOEIC mục tiêu > 750",
            "listening_goal_note": "Nghe hội thoại tự nhiên vào sáng/tối và giữ sức bền nghe 45 phút liên tục vào ca TOEIC 15h.",
        }

    non_review_index = (day - 1) - sum(1 for x in range(1, day) if x in FULL_TEST_DAYS or x % 7 == 0)
    cycle = non_review_index % 3
    if cycle == 0:
        return {
            "focus_type": "vocab_listen",
            "short_label": f"{comm_label} + TOEIC Nghe",
            "focus_title": f"Giao Tiếp {comm_label} (Sáng/Trưa/Tối) · Chiều 15h TOEIC Nghe & Tích Hợp",
            "focus_subtitle": f"07h nạp từ khóa & mẫu câu {comm_label} -> 12h nói phản xạ -> 15h–17h chuyên biệt ôn TOEIC -> 22h chốt phản xạ",
            "listening_goal_note": "Tách rõ giao tiếp thực tế (sáng/trưa/tối) và nghe bẫy ETS Part 1–4 (chiều 15h) để lên đều cả 2 mục tiêu.",
        }
    if cycle == 1:
        return {
            "focus_type": "listening_immersion",
            "short_label": f"{comm_label} + TOEIC L&S",
            "focus_title": f"Phản Xạ Nói {comm_label} (Sáng/Trưa/Tối) · Chiều 15h TOEIC Listening 2026",
            "focus_subtitle": f"07h/12h/22h: Shadowing & bật phản xạ {comm_label} · 15h–17h: Giải Listening 2026 + Speaking Q1–11 + Ngữ pháp",
            "listening_goal_note": "Luyện nối âm, tốc độ bản xứ US/UK/AU và bắt ý chính trong hội thoại công việc + bài thi TOEIC.",
        }
    return {
        "focus_type": "grammar_reading",
        "short_label": f"{comm_label} + TOEIC Đọc/Viết",
        "focus_title": f"Giao Tiếp {comm_label} (Sáng/Trưa/Tối) · Chiều 15h TOEIC Reading & Writing 750+",
        "focus_subtitle": f"07h/12h/22h: Từ khóa & mẫu câu {comm_label} · 15h–17h: Ngữ pháp 200+ câu + Reading Part 6–7 + Writing Q6–8",
        "listening_goal_note": "Sáng/Trưa/Tối giữ phản xạ nói mượt mà, còn 15h–17h tập trung tăng tốc độ đọc hiểu & viết chuẩn ETS.",
    }


def resolve_audio_file(audio_url: str) -> Path | None:
    if not audio_url or not audio_url.startswith("/media/audio/"):
        return None
    rel = audio_url.replace("/media/audio/", "", 1).lstrip("/")
    p = AUDIO_DIR / rel
    return p if p.exists() and p.is_file() else None


def _parse_comm_topic(conn: sqlite3.Connection, row: sqlite3.Row, day: int) -> dict[str, Any]:
    d = dict(row)
    dialogue = json.loads(d.pop("dialogue_json", "[]") or "[]")
    for idx, turn in enumerate(dialogue):
        voice = turn.get("voice") or ("US_M" if idx % 2 == 0 else "US_F")
        turn["audio_url"] = f"/api/audio/tts?text={quote(turn.get('en', ''))}&voice={voice}"

    p_rows = conn.execute(
        "SELECT * FROM communication_phrases WHERE topic_slug = ? ORDER BY order_index ASC",
        (d["slug"],),
    ).fetchall()
    all_phrases: list[dict[str, Any]] = []
    for pr in p_rows:
        pd = dict(pr)
        patterns = json.loads(pd.pop("patterns_json", "[]") or "[]")
        for pat in patterns:
            pat["audio_url"] = f"/api/audio/tts?text={quote(pat.get('en', ''))}&voice=US_F"
        pd["patterns"] = patterns
        pd["audio_us_url"] = f"/api/audio/tts?text={quote(pd['keyword'])}&voice=US_F"
        pd["audio_uk_url"] = f"/api/audio/tts?text={quote(pd['keyword'])}&voice=UK_M"
        pd["reflex_audio_url"] = f"/api/audio/tts?text={quote(pd['reflex_answer_en'])}&voice=US_M"
        all_phrases.append(pd)

    # Xoay vòng bộ 6 từ khóa trọng tâm mỗi lượt quay lại chủ đề (120 ngày / 24 chủ đề = 5 vòng)
    round_idx = (day - 1) // 24
    if len(all_phrases) > 6:
        start = (round_idx * 6) % len(all_phrases)
        focused = (all_phrases[start:] + all_phrases[:start])[:6]
    else:
        focused = all_phrases

    d["category_label"] = "Cuộc Sống Hàng Ngày" if d["category"] == "life" else "Tiếng Anh IT & Tech"
    d["dialogue"] = dialogue
    d["total_phrases"] = len(all_phrases)
    d["focus_phrases"] = focused
    d["all_phrases"] = all_phrases
    d["target_link"] = f"/communication?topic={d['slug']}"
    d["reflex_link"] = f"/communication?topic={d['slug']}&mode=reflex"
    d["dialogue_link"] = f"/communication?topic={d['slug']}&mode=dialogue"
    return d


def _pick_daily_communication(conn: sqlite3.Connection, day: int) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    has_table = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='communication_topics'"
    ).fetchone()
    if not has_table:
        return None, []

    life_rows = conn.execute(
        "SELECT * FROM communication_topics WHERE category = 'life' ORDER BY order_index ASC"
    ).fetchall()
    it_rows = conn.execute(
        "SELECT * FROM communication_topics WHERE category = 'it' ORDER BY order_index ASC"
    ).fetchall()
    if not life_rows and not it_rows:
        return None, []

    def _row_for_day(d_num: int) -> sqlite3.Row | None:
        if d_num % 2 == 1 and life_rows:
            return life_rows[((d_num - 1) // 2) % len(life_rows)]
        if it_rows:
            return it_rows[(max(0, (d_num // 2) - 1)) % len(it_rows)]
        return life_rows[(d_num - 1) % len(life_rows)] if life_rows else None

    today_row = _row_for_day(day)
    daily_comm = _parse_comm_topic(conn, today_row, day) if today_row else None

    yesterday_phrases: list[dict[str, Any]] = []
    if day > 1:
        y_row = _row_for_day(day - 1)
        if y_row:
            y_comm = _parse_comm_topic(conn, y_row, day - 1)
            for p in y_comm["focus_phrases"][:4]:
                p_copy = dict(p)
                p_copy["topic_title_vi"] = y_comm["title_vi"]
                p_copy["topic_slug"] = y_comm["slug"]
                yesterday_phrases.append(p_copy)

    return daily_comm, yesterday_phrases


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
                "comm_category": "life" if d % 2 == 1 else "it",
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

    # 0. Chủ đề Giao tiếp Cuộc sống / IT hôm nay + Ôn phản xạ hôm qua (07:00 / 12:00 / 22:00)
    daily_communication, yesterday_comm_phrases = _pick_daily_communication(conn, day)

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

    # 4. Audio Nghe Chọn Từ nhanh (Part 0)
    wp_rows = conn.execute(
        """
        SELECT * FROM questions
        WHERE part = 0 AND length(audio_url) > 0
        ORDER BY question_number ASC
        """
    ).fetchall()
    quick_word_pick = row_to_dict(wp_rows[(day - 1) % len(wp_rows)]) if wp_rows else None

    # 5. Chuyên đề Ngữ pháp trong ngày + 3 câu hỏi ôn tập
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

    # 6. Bài luyện nói / Shadowing & Bài luyện Viết ETS Q1-8
    spk_rows = conn.execute("SELECT * FROM speaking_prompts ORDER BY id ASC").fetchall()
    daily_speaking = row_to_dict(spk_rows[(day - 1) % len(spk_rows)]) if spk_rows else None

    wrt_rows = conn.execute("SELECT * FROM writing_prompts ORDER BY part ASC, id ASC").fetchall()
    daily_writing = row_to_dict(wrt_rows[(day - 1) % len(wrt_rows)]) if wrt_rows else None

    # 7. CA CHIỀU 15:00–17:00 (120 PHÚT) — CHUYÊN BIỆT ÔN THI TOEIC CHUẨN ETS 2026 (> 750)
    topic_query = (daily_grammar_theory or {}).get("topic", "")
    encoded_topic = quote(topic_query, safe="")
    grammar_link = f"/grammar?topic={encoded_topic}" if encoded_topic else "/grammar"

    if focus["focus_type"] == "review_mock":
        if day in FULL_TEST_DAYS:
            sorted_fulls = sorted(FULL_TEST_DAYS)
            full_idx = min(20, sorted_fulls.index(day) + 1)
            exam_id = f"toeic_full_{full_idx:02d}"
            afternoon_mission = {
                "title": f"TOEIC Full Test 2026 #{full_idx:02d} (200 Câu · Bấm Giờ Chuẩn ETS)",
                "subtitle": "15:00–17:00 (120p): Khối lượng chuẩn phòng thi thật — 45p Listening (100Q) + 75p Reading (100Q)",
                "est_minutes": 120,
                "target_link": f"/practice/{exam_id}?mode=exam",
                "badge": "TOEIC Full Test 200Q",
                "target_volume": "200 câu bấm giờ (Target >750: ≥155/200 đúng)",
            }
            afternoon_blocks = [
                {"time": "15:00–15:45", "duration_min": 45, "skill": "TOEIC Listening", "title": "100 câu Nghe Part 1–4 chuẩn ETS 2026", "target_link": f"/practice/{exam_id}?mode=exam"},
                {"time": "15:45–17:00", "duration_min": 75, "skill": "TOEIC Reading", "title": "100 câu Đọc Part 5–7 (tốc độ > 750)", "target_link": f"/practice/{exam_id}?mode=exam"},
            ]
        else:
            mini_idx = min(35, max(1, (day // 7) * 4))
            exam_id = f"toeic_mini_{mini_idx:02d}"
            afternoon_mission = {
                "title": f"Tổng Ôn TOEIC Tuần: Mini Test #{mini_idx:02d} (50Q) + Speaking & Writing ETS",
                "subtitle": "15:00–17:00 (120p): 45p Mini Test 50Q + Chữa sâu -> 40p TOEIC Writing Q6–8 -> 35p TOEIC Speaking Q1–11",
                "est_minutes": 120,
                "target_link": f"/practice/{exam_id}?mode=exam",
                "badge": "TOEIC 4 Kỹ Năng",
                "target_volume": "50 câu L&R + 1 bài Writing + 2 bài Speaking",
            }
            afternoon_blocks = [
                {"time": "15:00–15:45", "duration_min": 45, "skill": "TOEIC Mini 50Q", "title": f"Mini Test #{mini_idx:02d} + Chữa kỹ bẫy sai", "target_link": f"/practice/{exam_id}?mode=exam"},
                {"time": "15:45–16:25", "duration_min": 40, "skill": "TOEIC Writing", "title": (daily_writing or {}).get("title") or "Viết Email/Luận ETS Q6–8", "target_link": "/writing"},
                {"time": "16:25–17:00", "duration_min": 35, "skill": "TOEIC Speaking", "title": (daily_speaking or {}).get("title") or "Speaking Q1–11 AI Whisper", "target_link": "/speaking"},
            ]
    elif focus["focus_type"] == "vocab_listen":
        wp_idx = ((day - 1) % 35) + 1
        mix_idx = ((day - 1) % 20) + 1
        exam_id = f"toeic_4skill_{mix_idx:02d}"
        afternoon_mission = {
            "title": f"Ôn TOEIC 15h–17h: Bộ Tích Hợp #{mix_idx:02d} + Audio Chọn Từ #{wp_idx:02d} + Writing",
            "subtitle": "120 phút khoa học đủ target >750: 45p Đề tích hợp -> 40p Nghe bắt từ khóa -> 35p TOEIC Writing Q1–8",
            "est_minutes": 120,
            "target_link": f"/practice/{exam_id}?mode=practice",
            "badge": "TOEIC Tích Hợp 750+",
            "target_volume": "60–75 câu L&R + 1 bài Writing ETS",
        }
        afternoon_blocks = [
            {"time": "15:00–15:45", "duration_min": 45, "skill": "TOEIC 4-Skill", "title": f"Bộ Đề Tích Hợp 2026 #{mix_idx:02d} + Chữa chi tiết", "target_link": f"/practice/{exam_id}?mode=practice"},
            {"time": "15:45–16:25", "duration_min": 40, "skill": "TOEIC Listening", "title": f"Audio Nghe Chọn Từ #{wp_idx:02d} (Bắt âm & Từ đồng âm)", "target_link": f"/practice/toeic_word_pick_{wp_idx:02d}?mode=practice"},
            {"time": "16:25–17:00", "duration_min": 35, "skill": "TOEIC Writing", "title": (daily_writing or {}).get("title") or "Luyện Viết ETS 2026", "target_link": "/writing"},
        ]
    elif focus["focus_type"] == "listening_immersion":
        list_idx = ((day - 1) % 45) + 1
        exam_id = f"toeic_list_{list_idx:02d}"
        afternoon_mission = {
            "title": f"Ôn TOEIC 15h–17h: Listening 2026 #{list_idx:02d} + Ngữ Pháp Bẫy + Speaking Q1–11",
            "subtitle": "120 phút chuyên biệt TOEIC: 50p Listening Part 1–4 -> 35p 25 câu Ngữ pháp -> 35p TOEIC Speaking Q1–11",
            "est_minutes": 120,
            "target_link": f"/practice/{exam_id}?mode=practice",
            "badge": "TOEIC Listening 2026",
            "target_volume": "1 bộ Listening + 25 câu Ngữ pháp + 2 bài Speaking",
        }
        afternoon_blocks = [
            {"time": "15:00–15:50", "duration_min": 50, "skill": "TOEIC Listening", "title": f"Listening 2026 #{list_idx:02d} (Bẫy gián tiếp & Hội thoại 3 người)", "target_link": f"/practice/{exam_id}?mode=practice"},
            {"time": "15:50–16:25", "duration_min": 35, "skill": "TOEIC Grammar", "title": f"25 câu bẫy 750+: {topic_query or 'Ngữ pháp trọng tâm'}", "target_link": grammar_link},
            {"time": "16:25–17:00", "duration_min": 35, "skill": "TOEIC Speaking", "title": (daily_speaking or {}).get("title") or "Speaking Q1–11 AI Whisper", "target_link": "/speaking"},
        ]
    else:
        read_idx = ((day - 1) % 43) + 1
        exam_id = f"toeic_read_{read_idx:02d}"
        afternoon_mission = {
            "title": f"Ôn TOEIC 15h–17h: Công Thức Ngữ Pháp + Reading 750+ #{read_idx:02d} + Writing",
            "subtitle": "120 phút tăng tốc Reading/Writing: 30p Lý thuyết & 25 câu Part 5 -> 55p Reading Part 6–7 -> 35p Writing Q6–8",
            "est_minutes": 120,
            "target_link": f"/practice/{exam_id}?mode=practice",
            "badge": "TOEIC Reading & Writing",
            "target_volume": "25 câu Ngữ pháp + 1 bộ Reading 750+ + 1 bài Writing",
        }
        afternoon_blocks = [
            {"time": "15:00–15:30", "duration_min": 30, "skill": "TOEIC Grammar", "title": f"Công thức + 25 câu: {topic_query or 'Chuyên đề'}", "target_link": grammar_link},
            {"time": "15:30–16:25", "duration_min": 55, "skill": "TOEIC Reading", "title": f"Reading 750+ #{read_idx:02d} (Part 6–7 Chat & Multi-passage)", "target_link": f"/practice/{exam_id}?mode=practice"},
            {"time": "16:25–17:00", "duration_min": 35, "skill": "TOEIC Writing", "title": (daily_writing or {}).get("title") or "Viết Email/Luận ETS Q6–8", "target_link": "/writing"},
        ]

    morning_t = settings.get("morning_time") or "07:00"
    noon_t = settings.get("noon_time") or "12:00"
    afternoon_t = settings.get("afternoon_time") or "15:00"
    evening_t = settings.get("evening_time") or "22:00"

    comm_cat_short = (daily_communication or {}).get("category_label") or ("Cuộc Sống" if day % 2 == 1 else "IT & Tech")
    comm_topic_short = (daily_communication or {}).get("title_vi") or "Giao tiếp thực chiến"
    comm_focus_n = len((daily_communication or {}).get("focus_phrases") or [])

    timeline_slots = [
        {
            "slot": "morning",
            "time": f"{morning_t} (30p)",
            "title": f"Sáng: Giao tiếp {comm_cat_short}",
            "summary": f"10p ôn phản xạ hôm qua · 12p {comm_focus_n} từ khóa & mẫu câu · 8p nghe hội thoại",
            "target_link": (daily_communication or {}).get("target_link") or "/communication",
        },
        {
            "slot": "noon",
            "time": f"{noon_t} (30p)",
            "title": "Trưa: Nói Phản Xạ & Shadowing",
            "summary": f"15p bật phản xạ từ khóa (Micro AI) · 10p nhại hội thoại {comm_cat_short} · 5p thẻ nhanh",
            "target_link": (daily_communication or {}).get("reflex_link") or "/communication",
        },
        {
            "slot": "afternoon",
            "time": f"{afternoon_t}–17:00 (2h)",
            "title": f"Chiều: Ôn TOEIC ({afternoon_mission['badge']})",
            "summary": afternoon_mission.get("target_volume") or "120p chuyên biệt ôn thi TOEIC ETS 2026 > 750",
            "target_link": afternoon_mission["target_link"],
        },
        {
            "slot": "evening",
            "time": f"{evening_t} (30p)",
            "title": "Tối: Chốt Phản Xạ Trước Ngủ",
            "summary": f"12p ôn mẫu câu {comm_topic_short} · 10p nghe hội thoại · 8p củng cố từ & ngữ pháp",
            "target_link": (daily_communication or {}).get("dialogue_link") or "/communication",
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
        "daily_communication": daily_communication,
        "yesterday_communication_phrases": yesterday_comm_phrases,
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
