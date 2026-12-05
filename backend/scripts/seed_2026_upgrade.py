from __future__ import annotations

import asyncio
import json
import sys
import uuid
from pathlib import Path
from urllib.parse import quote

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from db.database import AUDIO_DIR, get_connection, init_db, row_to_dict
from scripts.data_banks.toeic_2026_master_bank import (
    WRITING_PROMPTS_2026,
    build_200_toeic_exams,
    build_full_120_day_4skill_roadmap,
    get_2026_audio_and_questions,
)
from scripts.data_banks.vocab_120_days_extra import build_vocab_days_61_to_120
from services.audio_generator import synthesize_dialogue_async, synthesize_line_async


async def _generate_new_2026_audio(tasks: list[tuple[list[tuple[str, str]], str]]) -> int:
    generated = 0
    for lines, fname in tasks:
        out_path = AUDIO_DIR / fname
        if out_path.exists() and out_path.stat().st_size > 1024:
            continue
        if len(lines) == 1:
            vkey, txt = lines[0]
            await synthesize_line_async(txt, out_path, voice_key=vkey)
        else:
            await synthesize_dialogue_async(lines, out_path)
        generated += 1
    return generated


def main() -> None:
    init_db()
    new_2026_qs, audio_tasks = get_2026_audio_and_questions()
    gen_cnt = asyncio.run(_generate_new_2026_audio(audio_tasks))
    print(f"2026 Audio synthesized: {gen_cnt} new MP3 files (checked {len(audio_tasks)})")

    conn = get_connection()
    try:
        # 1. Lấy pool câu hỏi gốc từ DB (Part 0, 1, 2, 3, 4, 5, 6, 7)
        base_rows = conn.execute(
            """
            SELECT * FROM questions
            WHERE exam_id IN ('toeic_full_01', 'toeic_word_pick_01', 'toeic_grammar_01')
               OR (exam_id = 'toeic_grammar_bank' AND question_number <= 360)
            """
        ).fetchall()
        pool: list[dict] = []
        for r in base_rows:
            d = row_to_dict(r)
            if d:
                pool.append(d)

        # Trộn thêm câu hỏi TOEIC 2026 mới lên đầu pool để xuất hiện xuyên suốt 200 bộ đề
        combined_pool = list(new_2026_qs) + pool
        exams, exam_questions = build_200_toeic_exams(combined_pool)

        # 2. Xóa các bộ đề mở rộng cũ (nếu re-run) và giữ 5 bộ đề gốc nguyên vẹn
        keep_ids = ("toeic_full_01", "toeic_mini_01", "toeic_grammar_01", "toeic_word_pick_01", "toeic_grammar_bank")
        placeholders = ",".join("?" for _ in keep_ids)
        conn.execute(f"DELETE FROM exams WHERE id NOT IN ({placeholders})", keep_ids)

        # 3. Insert 195 bộ đề mới (tổng = 200 bộ đề!)
        conn.executemany(
            """
            INSERT OR REPLACE INTO exams (
                id, title, subtitle, exam_type, target_score, duration_minutes, total_questions, source_tag
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    e["id"],
                    e["title"],
                    e["subtitle"],
                    e["exam_type"],
                    e["target_score"],
                    e["duration_minutes"],
                    e["total_questions"],
                    e["source_tag"],
                )
                for e in exams
            ],
        )

        # 4. Insert câu hỏi cho 195 bộ đề mới
        q_tuples = []
        for q in exam_questions:
            opts = q.get("options") if isinstance(q.get("options"), dict) else json.loads(q.get("options_json", "{}"))
            dist = (
                q.get("distractor_analysis")
                if isinstance(q.get("distractor_analysis"), dict)
                else json.loads(q.get("distractor_analysis_json", "{}"))
            )
            kv = (
                q.get("key_vocab")
                if isinstance(q.get("key_vocab"), list)
                else json.loads(q.get("key_vocab_json", "[]"))
            )
            q_tuples.append(
                (
                    q["id"],
                    q["exam_id"],
                    int(q["question_number"]),
                    int(q["part"]),
                    q.get("group_id", ""),
                    q.get("group_title", ""),
                    q.get("group_passage", ""),
                    q.get("group_passage_vi", ""),
                    q["prompt"],
                    json.dumps(opts, ensure_ascii=False),
                    q["correct_option"],
                    q.get("audio_url", ""),
                    q.get("image_url", ""),
                    q.get("transcript", ""),
                    q.get("transcript_vi", ""),
                    q.get("speaker_accents", "US"),
                    q.get("grammar_topic", ""),
                    q.get("grammar_formula", ""),
                    q.get("explanation_vi", ""),
                    json.dumps(dist, ensure_ascii=False),
                    json.dumps(kv, ensure_ascii=False),
                    q.get("difficulty", "750+"),
                )
            )

        conn.executemany(
            """
            INSERT OR REPLACE INTO questions (
                id, exam_id, question_number, part, group_id, group_title,
                group_passage, group_passage_vi, prompt, options_json,
                correct_option, audio_url, image_url, transcript, transcript_vi,
                speaker_accents, grammar_topic, grammar_formula, explanation_vi,
                distractor_analysis_json, key_vocab_json, difficulty
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            q_tuples,
        )

        # 5. Seed Writing Prompts (ETS 2026 Q1-5, Q6-7, Q8)
        conn.executemany(
            """
            INSERT OR REPLACE INTO writing_prompts (
                id, part, question_range, title, prompt_text, keywords_json,
                image_url, email_context_json, prep_seconds, write_seconds,
                min_words, sample_answer, scoring_criteria_vi, key_phrases_json, difficulty
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    w["id"],
                    int(w["part"]),
                    w["question_range"],
                    w["title"],
                    w["prompt_text"],
                    json.dumps(w.get("keywords", []), ensure_ascii=False),
                    w.get("image_url", ""),
                    json.dumps(w.get("email_context", {}), ensure_ascii=False),
                    int(w.get("prep_seconds", 60)),
                    int(w.get("write_seconds", 600)),
                    int(w.get("min_words", 12)),
                    w["sample_answer"],
                    w.get("scoring_criteria_vi", ""),
                    json.dumps(w.get("key_phrases", []), ensure_ascii=False),
                    w.get("difficulty", "750+"),
                )
                for w in WRITING_PROMPTS_2026
            ],
        )

        # 6. Mở rộng Kho Từ Vựng lên ĐỦ 120 NGÀY (giữ nguyên Ngày 1..60, bổ sung Ngày 61..120)
        existing_words = {
            r[0].strip().lower()
            for r in conn.execute("SELECT word FROM vocab_items").fetchall()
        }
        extra_vocab = build_vocab_days_61_to_120(existing_words)
        for v in extra_vocab:
            us_url = f"/api/audio/tts?text={quote(v['word'])}&voice=US_F"
            uk_url = f"/api/audio/tts?text={quote(v['word'])}&voice=UK_M"
            conn.execute(
                """
                INSERT OR IGNORE INTO vocab_items (
                    id, word, ipa, pos, meaning_vi, example_en, example_vi,
                    topic, day_number, toeic_part, audio_us_url, audio_uk_url, is_saved
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                """,
                (
                    f"voc_{uuid.uuid4().hex[:10]}",
                    v["word"],
                    v["ipa"],
                    v["pos"],
                    v["meaning_vi"],
                    v["example_en"],
                    v["example_vi"],
                    v["topic"],
                    int(v["day_number"]),
                    int(v["toeic_part"]),
                    us_url,
                    uk_url,
                ),
            )

        # 7. Nâng cấp Lộ trình thành ĐỦ 120 NGÀY (mỗi ngày 2h 15h-17h + 3 ca 30p) giữ trạng thái đã tick
        done_rows = {
            r["day_number"]: (r["is_completed"], r["completed_at"])
            for r in conn.execute("SELECT day_number, is_completed, completed_at FROM roadmap_items").fetchall()
        }
        conn.execute("DELETE FROM roadmap_items")
        roadmap_120 = build_full_120_day_4skill_roadmap()
        conn.executemany(
            """
            INSERT INTO roadmap_items (
                id, week_number, day_number, phase_name, title, focus_skill,
                description_vi, target_link, est_minutes, is_completed, completed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    it["id"],
                    it["week_number"],
                    it["day_number"],
                    it["phase_name"],
                    it["title"],
                    it["focus_skill"],
                    it["description_vi"],
                    it["target_link"],
                    it["est_minutes"],
                    done_rows.get(it["day_number"], (0, ""))[0],
                    done_rows.get(it["day_number"], (0, ""))[1],
                )
                for it in roadmap_120
            ],
        )

        conn.commit()
        tot_exams = conn.execute("SELECT COUNT(*) FROM exams").fetchone()[0]
        tot_qs = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        tot_wrt = conn.execute("SELECT COUNT(*) FROM writing_prompts").fetchone()[0]
        tot_rm = conn.execute("SELECT COUNT(*) FROM roadmap_items").fetchone()[0]
        tot_voc = conn.execute("SELECT COUNT(*) FROM vocab_items").fetchone()[0]
        max_vday = conn.execute("SELECT MAX(day_number) FROM vocab_items").fetchone()[0]
        print(
            f"UPGRADE_COMPLETE => exams={tot_exams}, questions={tot_qs}, writing_prompts={tot_wrt}, roadmap_days={tot_rm}, vocab={tot_voc}, max_vocab_day={max_vday}"
        )
    finally:
        conn.close()


if __name__ == "__main__":
    main()
