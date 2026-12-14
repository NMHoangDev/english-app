from __future__ import annotations

import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import app
from db.database import AUDIO_DIR, IMAGE_DIR, convert_raw_to_ets_score, get_connection, sm2_schedule
from services.speech_evaluator import evaluate_speaking_audio

client = TestClient(app)


def test_ets_score_conversion_bounds():
    assert convert_raw_to_ets_score(0, 100, "listening") == 5
    assert convert_raw_to_ets_score(100, 100, "listening") == 495
    assert convert_raw_to_ets_score(65, 100, "listening") >= 325
    assert convert_raw_to_ets_score(65, 100, "reading") >= 300
    assert 600 <= (convert_raw_to_ets_score(68, 100, "listening") + convert_raw_to_ets_score(65, 100, "reading")) <= 740


def test_sm2_schedule_progression():
    s1 = sm2_schedule(quality=4, ease_factor=2.5, interval_days=0, repetitions=0, lapses=0)
    assert s1["repetitions"] == 1
    assert s1["interval_days"] == 1

    s2 = sm2_schedule(quality=4, ease_factor=s1["ease_factor"], interval_days=s1["interval_days"], repetitions=s1["repetitions"], lapses=0)
    assert s2["repetitions"] == 2
    assert s2["interval_days"] == 6

    fail = sm2_schedule(quality=1, ease_factor=s2["ease_factor"], interval_days=s2["interval_days"], repetitions=s2["repetitions"], lapses=0)
    assert fail["repetitions"] == 0
    assert fail["lapses"] == 1


def test_full_exam_200_questions_and_grammar_explanations():
    res = client.get("/api/exams/toeic_full_01")
    assert res.status_code == 200
    data = res.json()
    questions = data["questions"]
    assert len(questions) == 200

    part_counts = {}
    for q in questions:
        part_counts[q["part"]] = part_counts.get(q["part"], 0) + 1
        assert q["correct_option"] in ("A", "B", "C", "D")
        assert q["explanation_vi"].strip()
        assert isinstance(q["distractor_analysis"], dict) and len(q["distractor_analysis"]) >= 3
        if q["part"] in (1, 2, 3, 4):
            assert q["audio_url"].startswith("/media/audio/")
            fname = q["audio_url"].replace("/media/audio/", "")
            assert (AUDIO_DIR / fname).exists(), f"Missing audio: {fname}"
        if q["part"] == 1:
            assert q["image_url"].startswith("/media/images/")
            iname = q["image_url"].replace("/media/images/", "")
            assert (IMAGE_DIR / iname).exists(), f"Missing image: {iname}"

    assert part_counts == {1: 6, 2: 25, 3: 39, 4: 30, 5: 30, 6: 16, 7: 54}


def test_submit_exam_vocab_srs_and_roadmap():
    # Nộp mini test với 10 câu đúng
    detail = client.get("/api/exams/toeic_mini_01").json()
    qs = detail["questions"]
    answers = [
        {"question_id": q["id"], "selected_option": q["correct_option"] if i < 35 else "D", "flagged": i == 0}
        for i, q in enumerate(qs)
    ]
    sub = client.post("/api/exams/toeic_mini_01/submit", json={"mode": "exam", "elapsed_seconds": 600, "answers": answers})
    assert sub.status_code == 200
    sub_data = sub.json()
    assert sub_data["attempt"]["total_score"] >= 600
    att_id = sub_data["attempt"]["id"]

    # Dọn dẹp attempt thử nghiệm để giữ sạch lịch sử thật cho Master
    conn = get_connection()
    try:
        conn.execute("DELETE FROM test_attempts WHERE id = ?", (att_id,))
        conn.commit()
    finally:
        conn.close()

    # Lưu từ mới & ôn SM-2
    v_res = client.post(
        "/api/vocab",
        json={"word": "reimburse_test", "ipa": "/ˌriːɪmˈbɜːrs/", "pos": "v", "meaning_vi": "hoàn tiền test", "topic": "Finance"},
    )
    assert v_res.status_code == 200
    vid = v_res.json()["id"]
    rev = client.post(f"/api/vocab/{vid}/review", json={"quality": 5})
    assert rev.status_code == 200
    assert rev.json()["repetitions"] >= 1
    client.delete(f"/api/vocab/{vid}")

    # Export bundle tương thích Firebase
    exp = client.get("/api/export/bundle")
    assert exp.status_code == 200
    assert exp.json()["format"] == "aevum-toeic650-firestore-v1"


def test_speaking_evaluator_with_real_native_mp3():
    # Dùng chính file audio mẫu Q1 để kiểm chứng Faster-Whisper nhận diện khớp văn bản
    sample_mp3 = AUDIO_DIR / "spk_q1_read_aloud.mp3"
    assert sample_mp3.exists()
    conn = get_connection()
    try:
        row = conn.execute("SELECT sample_answer FROM speaking_prompts WHERE id = 'spk_q1_read_aloud'").fetchone()
        target = row["sample_answer"]
    finally:
        conn.close()

    res = evaluate_speaking_audio(
        audio_bytes=sample_mp3.read_bytes(),
        source_ext=".mp3",
        target_text=target,
        task_type="read_aloud",
    )
    assert res["word_accuracy"] >= 85.0
    assert res["estimated_ets_score"] == 3
    assert res["wpm"] > 50


def test_12_grammar_topics_over_200_each_and_1000_vocab_60_days():
    topics_res = client.get("/api/grammar/topics")
    assert topics_res.status_code == 200
    topics = topics_res.json()
    assert len(topics) == 12
    for t in topics:
        assert t["count"] >= 200, f"{t['topic']} only has {t['count']} questions"
        assert t["summary_vi"].strip()
        assert len(t["formulas"]) >= 7, f"{t['topic']} only has {len(t['formulas'])} formulas"
        assert len(t["examples"]) == len(t["formulas"]), f"{t['topic']} formula/example mismatch"
        for ex in t["examples"]:
            assert ex.get("formula", "").strip()
            assert ex.get("usage_vi", "").strip()
            assert ex.get("en", "").strip()
            assert ex.get("vi", "").strip()

    q_res = client.get("/api/grammar/questions", params={"topic": topics[0]["topic"], "limit": 20, "offset": 0})
    assert q_res.status_code == 200
    q_data = q_res.json()
    assert q_data["total"] >= 200
    assert q_data["theory"] is not None
    assert len(q_data["items"]) == 20

    v_res = client.get("/api/vocab", params={"day": 120, "limit": 100})
    assert v_res.status_code == 200
    v_data = v_res.json()
    assert v_data["total_library"] >= 1500
    assert len(v_data["day_stats"]) == 120
    assert len(v_data["items"]) >= 6


def test_today_60_day_alternating_plan_and_4_slot_email_render(monkeypatch):
    # Kiểm tra kế hoạch luân phiên khoa học Ngày 1 (Từ vựng), Ngày 2 (Luyện nghe), Ngày 3 (Ngữ pháp), Ngày 7 (Tổng ôn)
    d1 = client.get("/api/today", params={"day": 1}).json()
    d2 = client.get("/api/today", params={"day": 2}).json()
    d3 = client.get("/api/today", params={"day": 3}).json()
    d7 = client.get("/api/today", params={"day": 7}).json()

    assert d1["focus_type"] == "vocab_listen"
    assert d2["focus_type"] == "listening_immersion"
    assert d3["focus_type"] == "grammar_reading"
    assert d7["focus_type"] == "review_mock"
    assert len(d2["yesterday_vocab"]) >= 15
    assert len(d2["today_vocab"]) >= 15
    assert d2["daily_listening"] is not None
    assert d2["daily_listening"]["audio_url"].startswith("/media/audio/")
    assert len(d2["timeline_slots"]) == 4

    # Kiểm tra Preview Email HTML chuẩn mobile cho cả 4 khung giờ (120 ngày đồng bộ + đầy đủ link học)
    for slot in ("morning", "noon", "afternoon", "evening"):
        prev = client.get("/api/reminders/preview", params={"slot": slot, "day": 2})
        assert prev.status_code == 200
        pdata = prev.json()
        assert "max-width:480px" in pdata["html"]
        assert "Ngày 2/120" in pdata["subject"] or "NGÀY 2/120" in pdata["html"]
        assert "/today?day=2" in pdata["html"]
        if slot == "morning":
            assert "Lịch Học Khoa Học 4 Ca · Ngày 2/120" in pdata["html"]
            assert "/communication?topic=" in pdata["html"]
            assert "/vocabulary?day=2" in pdata["html"]
            assert "/grammar?topic=" in pdata["html"]
        elif slot == "noon":
            assert "/communication?topic=" in pdata["html"]
        elif slot == "afternoon":
            assert "/speaking" in pdata["html"]
            assert "/writing" in pdata["html"]
            assert "/practice" in pdata["html"]
        elif slot == "evening":
            assert "/communication?topic=" in pdata["html"]

    # Kiểm tra cấu hình Settings được mask password an toàn
    s_res = client.get("/api/reminders/settings")
    assert s_res.status_code == 200
    s_data = s_res.json()["settings"]
    assert "smtp_password" not in s_data
    assert s_data["morning_time"] == "07:00"
    assert s_data["noon_time"] == "12:00"
    assert s_data["afternoon_time"] == "15:00"
    assert s_data["evening_time"] == "22:00"

    # Kiểm tra luồng gửi SMTP (mocked) + lưu log + chống lỗi khi test xong khôi phục cấu hình sạch
    from services import email_service

    sent_calls = []

    def fake_send(**kwargs):
        sent_calls.append(kwargs)
        return True

    monkeypatch.setattr(email_service, "_send_via_smtp", fake_send)
    conn = get_connection()
    orig_row = dict(conn.execute("SELECT * FROM reminder_settings WHERE id = 1").fetchone())
    try:
        conn.execute(
            "UPDATE reminder_settings SET smtp_user='demo@gmail.com', smtp_password='app_password_16ch', recipient_email='user@gmail.com' WHERE id = 1"
        )
        conn.commit()
        res = client.post("/api/reminders/send-test", json={"slot": "morning", "day": 2})
        assert res.status_code == 200
        rjson = res.json()
        assert rjson["ok"] is True
        assert rjson["audio_attached"] is True
        assert len(sent_calls) == 1
        assert "toeic" in sent_calls[0]["subject"].lower()
        conn.execute("DELETE FROM reminder_logs WHERE id = ?", (rjson["log_id"],))
        conn.execute(
            "UPDATE reminder_settings SET smtp_user=?, smtp_password=?, recipient_email=? WHERE id = 1",
            (orig_row["smtp_user"], orig_row["smtp_password"], orig_row["recipient_email"]),
        )
        conn.commit()
    finally:
        conn.close()


def test_200_exams_writing_studio_and_60_day_roadmap():
    stats = client.get("/api/exams/stats").json()
    assert stats["total"] == 200
    assert stats["by_type"]["full_test"] == 20
    assert stats["by_type"]["mini_test"] == 35
    assert stats["by_type"]["listening_drill"] == 45
    assert stats["by_type"]["audio_word_pick"] == 35
    assert stats["by_type"]["four_skill_mix"] == 20

    # Kiểm tra một đề Full Test mới 2026 đủ 200 câu và Lộ trình đủ 60 ngày
    f2 = client.get("/api/exams/toeic_full_02").json()
    assert len(f2["questions"]) == 200

    rm = client.get("/api/roadmap").json()
    assert rm["total"] == 120
    assert any(it["focus_skill"] == "writing" for it in rm["items"])
    assert any(it["day_number"] == 120 for it in rm["items"])

    # Kiểm tra Writing Studio Q1-5, Q6-7, Q8 & chấm điểm ETS 0-200
    prompts = client.get("/api/writing/prompts").json()
    assert len(prompts) >= 15
    assert {int(p["part"]) for p in prompts} == {1, 2, 3}

    q1 = next(p for p in prompts if p["part"] == 1)
    res_q1 = client.post(
        "/api/writing/evaluate",
        json={"prompt_id": q1["id"], "submitted_text": q1["sample_answer"]},
    )
    assert res_q1.status_code == 200
    eval_data = res_q1.json()
    assert eval_data["estimated_raw_score"] == 3
    assert eval_data["estimated_ets_score"] >= 160

    # Dọn dẹp writing attempt thử nghiệm
    conn = get_connection()
    try:
        conn.execute("DELETE FROM writing_attempts WHERE id = ?", (eval_data["id"],))
        conn.commit()
    finally:
        conn.close()


def test_24_communication_topics_life_and_it_with_patterns_and_reflex():
    # Kiểm tra tổng thể 24 chủ đề (12 Cuộc sống + 12 IT), 288 từ khóa, 864 mẫu câu thông dụng
    res = client.get("/api/communication/topics")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 24
    assert data["life_count"] == 12
    assert data["it_count"] == 12
    assert data["total_phrases"] == 288
    assert data["total_patterns"] == 864

    # Lọc riêng IT & tìm kiếm theo từ khóa
    it_only = client.get("/api/communication/topics", params={"category": "it"}).json()
    assert len(it_only["items"]) == 12
    assert all(it["category"] == "it" for it in it_only["items"])

    search_res = client.get("/api/communication/topics", params={"search": "standup"}).json()
    assert any(it["slug"] == "it_daily_standup" for it in search_res["items"])

    # Chi tiết 1 chủ đề IT: đủ 12 từ khóa × 3 mẫu câu + hội thoại 6 lượt + audio TTS
    detail_res = client.get("/api/communication/topics/it_daily_standup")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert len(detail["all_phrases"]) == 12
    assert len(detail["dialogue"]) == 6
    for ph in detail["all_phrases"]:
        assert len(ph["patterns"]) == 3
        assert ph["reflex_prompt_vi"].strip()
        assert ph["reflex_answer_en"].strip()
        assert ph["audio_us_url"].startswith("/api/audio/tts")

    # Kiểm tra luân phiên Cuộc sống (ngày lẻ) & IT (ngày chẵn) trong /api/today + ca chiều TOEIC có target_volume
    day1 = client.get("/api/today", params={"day": 1}).json()
    day2 = client.get("/api/today", params={"day": 2}).json()
    assert day1["daily_communication"]["category"] == "life"
    assert day2["daily_communication"]["category"] == "it"
    assert len(day2["yesterday_communication_phrases"]) >= 4
    assert day1["afternoon_mission"].get("target_volume")

    # Kiểm tra endpoint chấm phản xạ Whisper AI bằng file audio thật
    sample_mp3 = AUDIO_DIR / "spk_q1_read_aloud.mp3"
    assert sample_mp3.exists()
    with sample_mp3.open("rb") as fh:
        ev = client.post(
            "/api/communication/evaluate-reflex",
            data={
                "target_text": "Attention all passengers waiting at Gate Twelve.",
                "keyword": "passengers",
                "mode": "reflex",
            },
            files={"audio": ("sample.mp3", fh, "audio/mpeg")},
        )
    assert ev.status_code == 200
    ev_data = ev.json()
    assert ev_data["transcript_spoken"].strip()
    assert ev_data["reflex_tip_vi"].strip()
    assert isinstance(ev_data["keyword_hit"], bool)


def test_master_syllabus_12_vocab_topics_35_speaking_24_writing():
    res = client.get("/api/syllabus")
    assert res.status_code == 200
    data = res.json()
    s = data["summary"]
    assert s["comm_topics"] == 24
    assert s["grammar_topics"] == 12
    assert s["grammar_formulas"] >= 99
    assert s["vocab_topics"] == 12
    assert s["vocab_total"] >= 1500
    assert s["ipa_total"] == 20
    assert s["speaking_total"] == 35
    assert s["writing_total"] == 24
    assert s["exams_total"] == 200
    assert len(data["communication"]["life"]) == 12
    assert len(data["communication"]["it"]) == 12
    assert len(data["vocabulary"]) == 12
    assert len(data["speaking"]["ipa_groups"]) == 4
    assert len(data["speaking"]["ets_tasks"]) == 5
    assert len(data["writing"]) == 3
    assert len(data["toeic_parts"]) == 7

    # Kiểm tra /api/vocab trả về đúng 12 topic_stats đã chuẩn hóa
    v_res = client.get("/api/vocab", params={"topic": "IT, Tech & Digital", "limit": 50})
    assert v_res.status_code == 200
    v_data = v_res.json()
    assert len(v_data["topic_stats"]) == 12
    assert v_data["total_matched"] >= 100
