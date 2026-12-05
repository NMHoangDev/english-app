from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from db.database import AUDIO_DIR, IMAGE_DIR, get_connection, init_db
from scripts.data_banks.audio_word_pick import build_audio_word_pick_questions
from scripts.data_banks.grammar_generator_2400 import (
    CANONICAL_TOPICS,
    GRAMMAR_THEORIES,
    generate_all_2400_grammar_questions,
)
from scripts.data_banks.part1_part2 import get_part1_questions, get_part2_questions
from scripts.data_banks.part3_part4 import build_part3_questions, build_part4_questions
from scripts.data_banks.part5_grammar import PART5_BANK, get_part5_questions
from scripts.data_banks.part6_part7 import build_part6_questions, build_part7_questions
from scripts.data_banks.speaking_ipa_vocab_roadmap import (
    IPA_LESSONS,
    ROADMAP_ITEMS,
    SPEAKING_PROMPTS,
)
from scripts.data_banks.vocab_1000_part3 import get_1000_vocab_with_days
from scripts.scene_svg_builder import generate_all_scene_svgs
from services.audio_generator import synthesize_dialogue_async, synthesize_line_async


def _insert_questions(conn, questions: list[dict], audio_tasks: list[tuple[list[tuple[str, str]], Path]]) -> None:
    for q in questions:
        audio_url = ""
        if q.get("audio_filename"):
            fname = q["audio_filename"]
            audio_url = f"/media/audio/{fname}"
            if q.get("audio_turns"):
                audio_tasks.append((q["audio_turns"], AUDIO_DIR / fname))

        conn.execute(
            """
            INSERT OR REPLACE INTO questions (
                id, exam_id, question_number, part, group_id, group_title,
                group_passage, group_passage_vi, prompt, options_json, correct_option,
                audio_url, image_url, transcript, transcript_vi, speaker_accents,
                grammar_topic, grammar_formula, explanation_vi, distractor_analysis_json,
                key_vocab_json, difficulty
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                q["id"],
                q["exam_id"],
                q["question_number"],
                q["part"],
                q.get("group_id", ""),
                q.get("group_title", ""),
                q.get("group_passage", ""),
                q.get("group_passage_vi", ""),
                q["prompt"],
                json.dumps(q["options"], ensure_ascii=False),
                q["correct_option"],
                audio_url,
                q.get("image_url", ""),
                q.get("transcript", ""),
                q.get("transcript_vi", ""),
                q.get("speaker_accents", ""),
                q.get("grammar_topic", ""),
                q.get("grammar_formula", ""),
                q["explanation_vi"],
                json.dumps(q["distractor_analysis"], ensure_ascii=False),
                json.dumps(q.get("key_vocab", []), ensure_ascii=False),
                q.get("difficulty", "650+"),
            ),
        )


async def _run_audio_tasks(tasks: list[tuple[list[tuple[str, str]], Path]]) -> None:
    sem = asyncio.Semaphore(6)

    async def _worker(turns: list[tuple[str, str]], out_path: Path):
        if out_path.exists() and out_path.stat().st_size > 512:
            return
        async with sem:
            await synthesize_dialogue_async(turns, out_path, pause_seconds=0.55)

    await asyncio.gather(*[_worker(t, p) for t, p in tasks])


def seed_all(generate_audio: bool = True) -> dict[str, int]:
    init_db()
    generate_all_scene_svgs(IMAGE_DIR)

    conn = get_connection()
    audio_tasks: list[tuple[list[tuple[str, str]], Path]] = []

    try:
        # 1. Full Mock Test 200 Câu Chuẩn ETS (6 + 25 + 39 + 30 + 30 + 16 + 54 = 200)
        full_id = "toeic_full_01"
        conn.execute(
            """
            INSERT OR REPLACE INTO exams (id, title, subtitle, exam_type, target_score, duration_minutes, total_questions, source_tag)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                full_id,
                "ETS-Aligned TOEIC Full Mock Test #01 (200 Câu)",
                "Chuẩn cấu trúc thật 7 Parts: 100 Listening (đa giọng US/UK/AU/CA) + 100 Reading + Giải thích ngữ pháp 4 đáp án",
                "full_test",
                650,
                120,
                200,
                "ETS-Aligned Authentic",
            ),
        )
        full_questions = (
            get_part1_questions(full_id, start_num=1, count=6)
            + get_part2_questions(full_id, start_num=7, count=25)
            + build_part3_questions(full_id, start_num=32, conv_count=13)
            + build_part4_questions(full_id, start_num=71, talk_count=10)
            + get_part5_questions(full_id, start_num=101, count=30)
            + build_part6_questions(full_id, start_num=131, passage_count=4)
            + build_part7_questions(full_id, start_num=147, max_questions=54)
        )
        _insert_questions(conn, full_questions, audio_tasks)

        # 2. Mini Diagnostic Test 50 Câu (25 phút — Luyện nhanh & đánh giá trình độ)
        mini_id = "toeic_mini_01"
        conn.execute(
            """
            INSERT OR REPLACE INTO exams (id, title, subtitle, exam_type, target_score, duration_minutes, total_questions, source_tag)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                mini_id,
                "TOEIC 650+ Quick Diagnostic Mini Test (50 Câu)",
                "Đề rút gọn 25 phút đủ 7 Parts (25 Listening + 25 Reading) giúp kiểm tra nhanh năng lực và lỗ hổng ngữ pháp",
                "mini_test",
                650,
                25,
                50,
                "ETS-Aligned Quick Test",
            ),
        )
        mini_questions = (
            get_part1_questions(mini_id, start_num=1, count=3)
            + get_part2_questions(mini_id, start_num=4, count=7)
            + build_part3_questions(mini_id, start_num=11, conv_count=3)  # 9 câu
            + build_part4_questions(mini_id, start_num=20, talk_count=2)  # 6 câu (tổng L=25)
            + get_part5_questions(mini_id, start_num=26, count=12)
            + build_part6_questions(mini_id, start_num=38, passage_count=1)  # 4 câu
            + build_part7_questions(mini_id, start_num=42, max_questions=9)  # 9 câu (tổng R=25)
        )
        # Dùng chung audio gốc của full_01 cho mini_01 để tiết kiệm thời gian & dung lượng mà vẫn có audio thật 100%!
        for q in mini_questions:
            if q["part"] in (1, 2, 3, 4):
                # Map về audio tương ứng của toeic_full_01 nếu trùng nội dung
                if q["part"] == 1:
                    q["audio_filename"] = f"toeic_full_01_p1_q{q['question_number']}.mp3"
                    q["audio_turns"] = None
                elif q["part"] == 2:
                    idx = q["question_number"] - 3
                    q["audio_filename"] = f"toeic_full_01_p2_q{idx + 6}.mp3"
                    q["audio_turns"] = None
                elif q["part"] == 3:
                    g_idx = (q["question_number"] - 11) // 3 + 1
                    q["audio_filename"] = f"toeic_full_01_p3_g{g_idx}.mp3"
                    q["audio_turns"] = None
                elif q["part"] == 4:
                    g_idx = (q["question_number"] - 20) // 3 + 1
                    q["audio_filename"] = f"toeic_full_01_p4_g{g_idx}.mp3"
                    q["audio_turns"] = None
        _insert_questions(conn, mini_questions, audio_tasks)

        # 3. Bộ Đề Chuyên Sâu Ngữ Pháp Part 5 (36 câu thực chiến)
        grammar_id = "toeic_grammar_01"
        conn.execute(
            """
            INSERT OR REPLACE INTO exams (id, title, subtitle, exam_type, target_score, duration_minutes, total_questions, source_tag)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                grammar_id,
                "Bộ Đề Ngữ Pháp Thực Chiến TOEIC 650+ (36 Câu Trọng Tâm)",
                "Phủ trọn 12 chuyên đề hay thi nhất: Word Form, Thì, Mệnh đề quan hệ, Đảo ngữ, Giả định, Liên từ/Giới từ",
                "grammar_drill",
                650,
                25,
                len(PART5_BANK),
                "Grammar Mastery",
            ),
        )
        grammar_questions = get_part5_questions(grammar_id, start_num=1, count=len(PART5_BANK))
        _insert_questions(conn, grammar_questions, audio_tasks)

        # 4. Bộ Đề Audio Nghe Chọn Từ (36 câu Minimal Pairs / Homophones)
        wp_id = "toeic_word_pick_01"
        wp_questions = build_audio_word_pick_questions(wp_id)
        conn.execute(
            """
            INSERT OR REPLACE INTO exams (id, title, subtitle, exam_type, target_score, duration_minutes, total_questions, source_tag)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                wp_id,
                "Audio Nghe Chọn Từ Chuẩn Bản Xứ (36 Câu Bẫy Âm Thanh)",
                "Nghe câu tiếng Anh bản xứ US/UK/AU/CA và chọn đúng từ bị khuyết giữa các cặp từ phát âm gần giống",
                "audio_word_pick",
                650,
                20,
                len(wp_questions),
                "Native Audio Word-Pick",
            ),
        )
        _insert_questions(conn, wp_questions, audio_tasks)

        # 5. Seed IPA Lessons (20 bài học IPA & Minimal Pairs)
        for lid, sym, cat, title_vi, mouth_vi, exs, spoken_sample in IPA_LESSONS:
            us_fname = f"{lid}_us.mp3"
            uk_fname = f"{lid}_uk.mp3"
            audio_tasks.append(([("US_F", spoken_sample)], AUDIO_DIR / us_fname))
            audio_tasks.append(([("UK_M", spoken_sample)], AUDIO_DIR / uk_fname))
            conn.execute(
                """
                INSERT OR REPLACE INTO ipa_lessons (id, symbol, category, title_vi, mouth_guide_vi, examples_json, audio_us_url, audio_uk_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (lid, sym, cat, title_vi, mouth_vi, json.dumps(exs, ensure_ascii=False), f"/media/audio/{us_fname}", f"/media/audio/{uk_fname}"),
            )

        # 6. Seed Speaking Prompts (Q1-Q11 + 6 Shadowing)
        for sp in SPEAKING_PROMPTS:
            sp_fname = f"{sp['id']}.mp3"
            audio_tasks.append(([("US_M", sp["sample_answer"])], AUDIO_DIR / sp_fname))
            conn.execute(
                """
                INSERT OR REPLACE INTO speaking_prompts (
                    id, task_type, question_range, title, prompt_text, info_card_json,
                    image_url, prep_seconds, speak_seconds, sample_answer, sample_audio_url,
                    key_phrases_json, grammar_notes_vi
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    sp["id"],
                    sp["task_type"],
                    sp["question_range"],
                    sp["title"],
                    sp["prompt_text"],
                    json.dumps(sp.get("info_card", {}), ensure_ascii=False),
                    sp.get("image_url", ""),
                    sp["prep_seconds"],
                    sp["speak_seconds"],
                    sp["sample_answer"],
                    f"/media/audio/{sp_fname}",
                    json.dumps(sp.get("key_phrases", []), ensure_ascii=False),
                    sp.get("grammar_notes_vi", ""),
                ),
            )

        # 7. Seed 12 Lý thuyết Ngữ pháp & Ngân hàng 2.460+ câu Ngữ pháp (>=200 câu/chuyên đề)
        for th in GRAMMAR_THEORIES:
            conn.execute(
                """
                INSERT OR REPLACE INTO grammar_theories (
                    topic, order_index, summary_vi, formulas_json, signal_words_json, examples_json, traps_vi
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    th["topic"],
                    th["order_index"],
                    th["summary_vi"],
                    json.dumps(th["formulas"], ensure_ascii=False),
                    json.dumps(th["signal_words"], ensure_ascii=False),
                    json.dumps(th["examples"], ensure_ascii=False),
                    th["traps_vi"],
                ),
            )

        conn.execute(
            """
            INSERT OR REPLACE INTO exams (id, title, subtitle, exam_type, target_score, duration_minutes, total_questions, source_tag)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "toeic_grammar_bank",
                "Kho 2.460+ Câu Ngữ Pháp Chuẩn (12 Chuyên Đề × 205 Câu)",
                "Luyện chuyên sâu mọi chủ điểm Part 5–6 kèm lý thuyết đầu bài và giải thích từng lựa chọn A/B/C/D",
                "grammar_drill",
                650,
                60,
                2460,
                "Grammar 2400+ Mastery",
            ),
        )
        grammar_2400 = generate_all_2400_grammar_questions()
        _insert_questions(conn, grammar_2400, audio_tasks)

        # 8. Seed ĐÚNG 1.000 Từ Vựng TOEIC 650+ chia đều 60 Ngày (giữ nguyên tiến độ ôn SRS đã lưu)
        vocab_1000 = get_1000_vocab_with_days()
        for idx, v in enumerate(vocab_1000):
            us_url = f"/api/audio/tts?text={v['word']}&voice=US_F"
            uk_url = f"/api/audio/tts?text={v['word']}&voice=UK_M"
            existing = conn.execute("SELECT id, is_saved FROM vocab_items WHERE word = ?", (v["word"],)).fetchone()
            if existing is None:
                is_saved = 1 if v["day_number"] == 1 else 0
                conn.execute(
                    """
                    INSERT INTO vocab_items (
                        id, word, ipa, pos, meaning_vi, example_en, example_vi,
                        topic, day_number, toeic_part, audio_us_url, audio_uk_url, is_saved
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        v["id"],
                        v["word"],
                        v["ipa"],
                        v["pos"],
                        v["meaning_vi"],
                        v["example_en"],
                        v["example_vi"],
                        v["topic"],
                        v["day_number"],
                        v["toeic_part"],
                        us_url,
                        uk_url,
                        is_saved,
                    ),
                )
            else:
                conn.execute(
                    """
                    UPDATE vocab_items
                    SET day_number = ?, ipa = ?, pos = ?, meaning_vi = ?, example_en = ?, example_vi = ?, topic = ?
                    WHERE id = ?
                    """,
                    (
                        v["day_number"],
                        v["ipa"],
                        v["pos"],
                        v["meaning_vi"],
                        v["example_en"],
                        v["example_vi"],
                        v["topic"],
                        existing["id"],
                    ),
                )

        # 8. Seed 8-Week 650+ Study Roadmap (giữ nguyên trạng thái is_completed nếu đã tick)
        for rm in ROADMAP_ITEMS:
            existing = conn.execute("SELECT is_completed, completed_at FROM roadmap_items WHERE id = ?", (rm["id"],)).fetchone()
            is_done = existing["is_completed"] if existing else 0
            done_at = existing["completed_at"] if existing else ""
            conn.execute(
                """
                INSERT OR REPLACE INTO roadmap_items (
                    id, week_number, day_number, phase_name, title, focus_skill,
                    description_vi, target_link, est_minutes, is_completed, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rm["id"],
                    rm["week"],
                    rm["day"],
                    rm["phase"],
                    rm["title"],
                    rm["skill"],
                    rm["desc"],
                    rm["link"],
                    rm["mins"],
                    is_done,
                    done_at,
                ),
            )

        # 9. Seed nguồn Agent-Reach chuẩn ETS đã xác thực
        seeded_sources = [
            (
                "ar_ets_lr",
                "web",
                "ETS Official TOEIC Listening and Reading Test Format & Handbook",
                "https://www.eu.ets.org/toeic/about/listening-reading.html",
                "TOEIC L&R Structure",
                "Xác thực cấu trúc chuẩn 200 câu (45p Listening 100 câu Part 1-4 + 75p Reading 100 câu Part 5-7, thang điểm 10-990).",
                ["Part 1: 6 Photographs", "Part 2: 25 Question-Response", "Part 3: 39 Conversations", "Part 4: 30 Short Talks", "Part 5-7: 100 Reading"],
            ),
            (
                "ar_ets_sw",
                "web",
                "ETS Official TOEIC Speaking Test Format (11 Questions)",
                "https://www.ets.org/toeic/about/speaking-writing.html",
                "TOEIC Speaking Rubric",
                "Cấu trúc 11 câu TOEIC Speaking (0-200): Q1-2 Đọc to, Q3-4 Mô tả tranh, Q5-7 Trả lời câu hỏi, Q8-10 Đọc thông tin bảng biểu, Q11 Nêu quan điểm.",
                ["Q1-2: 45s prep / 45s speak", "Q3-4: 45s prep / 30s speak", "Q5-7: 3s prep / 15-30s speak", "Q8-10: 45s read table / 15-30s speak", "Q11: 45s prep / 60s speak"],
            ),
            (
                "ar_yt_p1",
                "youtube",
                "TOEIC Listening Part 1: Photographs - Practice & Tips (E2 TOEIC)",
                "https://www.youtube.com/watch?v=SaV2m8jtaRI",
                "YouTube Native Practice",
                "Video luyện kỹ năng loại trừ bẫy tranh Part 1 thu thập qua Agent-Reach YouTube channel.",
                ["Nhận diện thì hiện tại tiếp diễn vs bị động hoàn thành", "Tránh bẫy từ đồng âm danh từ"],
            ),
            (
                "ar_yt_full",
                "youtube",
                "TOEIC Full Listening Test Practice (Answers + Transcript)",
                "https://www.youtube.com/watch?v=x927uhj15IY",
                "YouTube Full Listening",
                "Bài luyện nghe tổng hợp có phụ đề & đáp án thu thập qua Agent-Reach YouTube search.",
                ["Luyện sức bền nghe liên tục 45 phút", "Phân biệt giọng Mỹ - Anh - Úc - Canada"],
            ),
        ]
        for sid, ch, title, url, topic, sum_vi, notes in seeded_sources:
            conn.execute(
                """
                INSERT OR IGNORE INTO agent_reach_sources (id, channel, title, url, topic, summary_vi, extracted_notes_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (sid, ch, title, url, topic, sum_vi, json.dumps(notes, ensure_ascii=False)),
            )

        conn.commit()
    finally:
        conn.close()

    if generate_audio and audio_tasks:
        asyncio.run(_run_audio_tasks(audio_tasks))

    return {
        "full_test_questions": len(full_questions),
        "mini_test_questions": len(mini_questions),
        "grammar_questions": len(grammar_questions),
        "grammar_bank_2400": len(grammar_2400),
        "word_pick_questions": len(wp_questions),
        "ipa_lessons": len(IPA_LESSONS),
        "speaking_prompts": len(SPEAKING_PROMPTS),
        "core_vocab_60_days": len(vocab_1000),
        "roadmap_milestones": len(ROADMAP_ITEMS),
        "audio_files_prepared": len(audio_tasks),
    }


if __name__ == "__main__":
    summary = seed_all(generate_audio=True)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
