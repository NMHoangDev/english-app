from __future__ import annotations

import html
import smtplib
import sqlite3
import ssl
import uuid
from email.mime.audio import MIMEAudio
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
from pathlib import Path
from typing import Any
from urllib.parse import quote

import certifi

from services.study_planner import build_daily_study_plan, vn_now

SLOT_META = {
    "morning": {
        "emoji": "🌅",
        "time_label": "07:00 Sáng (30p)",
        "headline": "Giao tiếp Cuộc Sống / IT — Từ khóa + Mẫu câu phản xạ + Nghe hội thoại",
        "badge_bg": "#dbeafe",
        "badge_fg": "#1d4ed8",
    },
    "noon": {
        "emoji": "☀️",
        "time_label": "12:00 Trưa (30p)",
        "headline": "Luyện Nói Phản Xạ (Reflex) & Shadowing Cuộc Sống / IT",
        "badge_bg": "#fef3c7",
        "badge_fg": "#b45309",
    },
    "afternoon": {
        "emoji": "🎯",
        "time_label": "15:00–17:00 Chiều (2 Tiếng)",
        "headline": "Chuyên biệt Ôn thi TOEIC 2026 đủ khối lượng mục tiêu > 750",
        "badge_bg": "#d1fae5",
        "badge_fg": "#047857",
    },
    "evening": {
        "emoji": "🌙",
        "time_label": "22:00 Tối (30p)",
        "headline": "Ôn Phản Xạ Giao Tiếp Cuộc Sống / IT & Nghe thư giãn trước ngủ",
        "badge_bg": "#ede9fe",
        "badge_fg": "#6d28d9",
    },
}


def _esc(val: Any) -> str:
    return html.escape(str(val or ""), quote=True)


def _render_comm_phrase_card(
    phrase: dict[str, Any],
    base_url: str,
    reflex_url: str,
    tag_text: str,
    tag_bg: str,
    tag_fg: str,
    show_answer: bool = True,
) -> str:
    kw = str(phrase.get("keyword", ""))
    ipa = str(phrase.get("ipa", ""))
    meaning = str(phrase.get("meaning_vi", ""))
    patterns = phrase.get("patterns") or []
    tts_kw = f"{base_url}/api/audio/tts?text={quote(kw)}&voice=US_F"
    patterns_html = ""
    if show_answer:
        for pat in patterns[:2]:
            p_en = str(pat.get("en", ""))
            p_vi = str(pat.get("vi", ""))
            tts_pat = f"{base_url}/api/audio/tts?text={quote(p_en)}&voice=US_M"
            patterns_html += (
                f"<div style='background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px 10px;margin-top:6px;'>"
                f"<div style='font-size:13px;font-weight:700;color:#0f172a;'>“{_esc(p_en)}”</div>"
                f"<div style='font-size:11px;color:#64748b;margin-top:2px;'>{_esc(p_vi)}</div>"
                f"<div style='margin-top:5px;'><a href='{_esc(tts_pat)}' style='color:#1d4ed8;font-size:11px;font-weight:700;text-decoration:none;'>🔊 Nghe mẫu câu</a></div>"
                f"</div>"
            )
    else:
        reflex_prompt = str(phrase.get("reflex_prompt_vi", ""))
        patterns_html = (
            f"<div style='background:#fffbeb;border:1px dashed #f59e0b;border-radius:10px;padding:9px 11px;margin-top:8px;'>"
            f"<div style='font-size:11px;font-weight:800;color:#b45309;'>⚡ Tình huống phản xạ (Hãy tự nói thành tiếng bằng tiếng Anh):</div>"
            f"<div style='font-size:13px;font-weight:700;color:#78350f;margin-top:3px;'>{_esc(reflex_prompt)}</div>"
            f"</div>"
        )

    return f"""
    <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:16px;padding:14px 16px;margin-bottom:10px;">
      <div style="margin-bottom:5px;">
        <span style="display:inline-block;background:{tag_bg};color:{tag_fg};font-size:11px;font-weight:800;padding:3px 9px;border-radius:999px;">{_esc(tag_text)}</span>
      </div>
      <div style="font-size:19px;font-weight:900;color:#0f172a;line-height:1.25;">
        {_esc(kw)} <span style="font-size:13px;font-weight:500;color:#64748b;margin-left:4px;">{_esc(ipa)}</span>
      </div>
      <div style="font-size:14px;font-weight:700;color:#0369a1;margin-top:3px;">{_esc(meaning)}</div>
      {patterns_html}
      <div style="margin-top:9px;">
        <a href="{_esc(tts_kw)}" style="display:inline-block;background:#eff6ff;color:#1d4ed8;text-decoration:none;font-size:12px;font-weight:700;padding:6px 11px;border-radius:9px;border:1px solid #bfdbfe;margin-right:6px;">🔊 Nghe từ khóa</a>
        <a href="{_esc(reflex_url)}" style="display:inline-block;background:#ecfdf5;color:#047857;text-decoration:none;font-size:12px;font-weight:700;padding:6px 11px;border-radius:9px;border:1px solid #a7f3d0;">🎙️ Luyện nói phản xạ</a>
      </div>
    </div>
    """


def _render_flashcard_block(
    vocab: dict[str, Any],
    base_url: str,
    tag_text: str,
    tag_bg: str,
    tag_fg: str,
) -> str:
    word = str(vocab.get("word", ""))
    ipa = str(vocab.get("ipa", ""))
    pos = str(vocab.get("pos", ""))
    meaning = str(vocab.get("meaning_vi", ""))
    ex_en = str(vocab.get("example_en", ""))
    ex_vi = str(vocab.get("example_vi", ""))
    tts_us = f"{base_url}/api/audio/tts?text={quote(word)}&voice=US_F"
    tts_ex = f"{base_url}/api/audio/tts?text={quote(ex_en or word)}&voice=US_M"

    return f"""
    <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:16px;padding:14px 16px;margin-bottom:10px;box-shadow:0 1px 3px rgba(15,23,42,0.04);">
      <div style="margin-bottom:6px;">
        <span style="display:inline-block;background:{tag_bg};color:{tag_fg};font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;">{_esc(tag_text)}</span>
        <span style="display:inline-block;background:#f1f5f9;color:#475569;font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px;margin-left:4px;">{_esc(pos)}</span>
      </div>
      <div style="font-size:20px;font-weight:800;color:#0f172a;line-height:1.25;">
        {_esc(word)} <span style="font-size:14px;font-weight:500;color:#64748b;margin-left:4px;">{_esc(ipa)}</span>
      </div>
      <div style="font-size:15px;font-weight:700;color:#0369a1;margin-top:4px;">{_esc(meaning)}</div>
      {f'<div style="font-size:13px;color:#334155;margin-top:8px;padding-top:8px;border-top:1px dashed #e2e8f0;line-height:1.45;">“{_esc(ex_en)}”<br/><span style="color:#64748b;font-size:12px;">{_esc(ex_vi)}</span></div>' if ex_en else ''}
      <div style="margin-top:10px;">
        <a href="{_esc(tts_us)}" style="display:inline-block;background:#eff6ff;color:#1d4ed8;text-decoration:none;font-size:12px;font-weight:700;padding:7px 12px;border-radius:10px;border:1px solid #bfdbfe;margin-right:6px;">🔊 Nghe từ</a>
        {f'<a href="{_esc(tts_ex)}" style="display:inline-block;background:#f8fafc;color:#334155;text-decoration:none;font-size:12px;font-weight:700;padding:7px 12px;border-radius:10px;border:1px solid #cbd5e1;">🎧 Nghe ví dụ</a>' if ex_en else ''}
      </div>
    </div>
    """


def render_reminder_email(
    conn: sqlite3.Connection,
    slot: str = "morning",
    day_override: int | None = None,
) -> dict[str, Any]:
    slot_key = slot if slot in SLOT_META else "morning"
    meta = SLOT_META[slot_key]
    settings_row = conn.execute("SELECT * FROM reminder_settings WHERE id = 1").fetchone()
    settings = dict(settings_row) if settings_row else {}
    base_url = (settings.get("public_app_url") or "http://127.0.0.1:3020").rstrip("/")
    attach_audio = bool(settings.get("attach_audio", 1))

    plan = build_daily_study_plan(conn, day_override=day_override)
    day = plan["day_number"]
    daily_comm = plan.get("daily_communication")
    yesterday_comm = plan.get("yesterday_communication_phrases") or []
    yesterday_cards = plan["yesterday_vocab"]
    today_cards = plan["today_vocab"]
    listening = plan["daily_listening"]
    word_pick = plan["quick_word_pick"]
    grammar_theory = plan["daily_grammar_theory"]
    grammar_qs = plan["daily_grammar_questions"]
    mission = plan["afternoon_mission"]

    today_url = f"{base_url}/today?day={day}&slot={slot_key}"
    mission_url = f"{base_url}{mission['target_link']}"
    vocab_url = f"{base_url}/vocabulary?day={day}"
    grammar_topic = (grammar_theory or {}).get("topic", "")
    grammar_url = f"{base_url}/grammar?topic={quote(grammar_topic, safe='')}" if grammar_topic else f"{base_url}/grammar"
    speaking_url = f"{base_url}/speaking"
    writing_url = f"{base_url}/writing"
    practice_url = f"{base_url}/practice"
    comm_slug = (daily_comm or {}).get("slug", "")
    comm_url = f"{base_url}/communication?topic={comm_slug}" if comm_slug else f"{base_url}/communication"
    comm_reflex_url = f"{base_url}/communication?topic={comm_slug}&mode=reflex" if comm_slug else f"{base_url}/communication"
    comm_dialogue_url = f"{base_url}/communication?topic={comm_slug}&mode=dialogue" if comm_slug else f"{base_url}/communication"
    comm_cat_label = (daily_comm or {}).get("category_label") or ("Cuộc Sống" if day % 2 == 1 else "IT & Tech")
    comm_title = (daily_comm or {}).get("title_vi") or "Giao Tiếp Thực Chiến"

    subject = f"{meta['emoji']} Ngày {day}/120 ({meta['time_label']}): {comm_cat_label} — {comm_title} · Chiều TOEIC"
    if slot_key == "noon":
        subject = f"☀️ Phản Xạ Nói 12h · Ngày {day}/120: {comm_title}"
    elif slot_key == "afternoon":
        subject = f"🎯 TOEIC 15:00–17:00 Ngày {day}/120: {mission['title']}"
    elif slot_key == "evening":
        subject = f"🌙 Chốt Phản Xạ Trước Ngủ Ngày {day}/120: {comm_title}"

    # Chọn danh sách thẻ theo khung giờ để tối ưu màn hình điện thoại (không bị quá dài hoặc loãng)
    sections_html: list[str] = []

    if slot_key == "morning":
        # 0. Tóm tắt kế hoạch ĐỒNG BỘ 4 ca ngay ở Email sáng 07:00
        blocks = plan.get("afternoon_blocks") or []
        block_summary = " → ".join(f"{b['skill']} ({b['duration_min']}p)" for b in blocks)
        sections_html.append(
            f"""
            <div style="background:#ffffff;border:2px solid #3b82f6;border-radius:18px;padding:14px 16px;margin-bottom:14px;">
              <div style="font-size:11px;font-weight:800;color:#1d4ed8;text-transform:uppercase;">🧭 Lịch Học Khoa Học 4 Ca · Ngày {day}/120</div>
              <div style="font-size:12px;font-weight:700;color:#0f172a;margin-top:4px;">{_esc(plan.get('phase_name', ''))}</div>
              <div style="font-size:12px;color:#334155;margin-top:6px;line-height:1.55;">
                • <b>07:00 (30p · Giao tiếp):</b> {_esc(comm_cat_label)} — Từ khóa, mẫu câu phản xạ &amp; hội thoại<br/>
                • <b>12:00 (30p · Phản xạ Nói):</b> Bật câu theo tình huống + Shadowing Micro AI<br/>
                • <b>15:00–17:00 (2h · Ôn TOEIC):</b> {_esc(block_summary)}<br/>
                • <b>22:00 (30p · Chốt ngủ):</b> Ôn mẫu câu phản xạ hôm nay + Nghe thư giãn
              </div>
            </div>
            """
        )

        # 1. Chủ đề Giao Tiếp Cuộc Sống / IT + Mẫu câu ứng với từ khóa (Trọng tâm buổi sáng)
        if daily_comm:
            focus_phrases = (daily_comm.get("focus_phrases") or [])[:5]
            comm_cards_html = "".join(
                _render_comm_phrase_card(
                    p,
                    base_url,
                    comm_reflex_url,
                    f"{comm_cat_label} · Mẫu câu #{i}",
                    "#dbeafe" if daily_comm.get("category") == "life" else "#e0e7ff",
                    "#1d4ed8" if daily_comm.get("category") == "life" else "#4338ca",
                    show_answer=True,
                )
                for i, p in enumerate(focus_phrases, start=1)
            )
            sections_html.append(
                f"""
                <div style="margin-bottom:16px;">
                  <div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:16px;padding:14px 16px;margin-bottom:10px;">
                    <div style="font-size:11px;font-weight:800;color:#1d4ed8;text-transform:uppercase;">🗣️ CHỦ ĐỀ GIAO TIẾP SÁNG NAY · {_esc(comm_cat_label)}</div>
                    <div style="font-size:17px;font-weight:900;color:#0f172a;margin-top:4px;">{_esc(daily_comm['title_vi'])}</div>
                    <div style="font-size:12px;color:#334155;margin-top:4px;line-height:1.45;">{_esc(daily_comm['situation_vi'])}</div>
                    <div style="margin-top:10px;">
                      <a href="{_esc(comm_url)}" style="display:inline-block;background:#2563eb;color:#ffffff;text-decoration:none;font-size:12px;font-weight:800;padding:9px 13px;border-radius:10px;margin-right:6px;">🗣️ Mở đủ 12 Từ Khóa &amp; 36 Mẫu Câu</a>
                      <a href="{_esc(comm_dialogue_url)}" style="display:inline-block;background:#ffffff;color:#1d4ed8;text-decoration:none;font-size:12px;font-weight:800;padding:8px 12px;border-radius:10px;border:1px solid #93c5fd;">🎧 Nghe Hội Thoại</a>
                    </div>
                  </div>
                  {comm_cards_html}
                </div>
                """
            )

        # 2. Ôn phản xạ giao tiếp hôm qua
        if yesterday_comm:
            y_comm_html = "".join(
                _render_comm_phrase_card(
                    p,
                    base_url,
                    f"{base_url}/communication?topic={p.get('topic_slug', '')}&mode=reflex",
                    "🔁 Ôn phản xạ hôm qua",
                    "#fef3c7",
                    "#b45309",
                    show_answer=False,
                )
                for p in yesterday_comm[:3]
            )
            sections_html.append(
                f"""
                <div style="margin-bottom:16px;">
                  <div style="font-size:14px;font-weight:800;color:#92400e;margin-bottom:8px;">🔁 Ôn Phản Xạ Hôm Qua (Thử tự nói ra tiếng Anh trước khi mở đáp án)</div>
                  {y_comm_html}
                </div>
                """
            )

        # 3. Audio luyện nghe mỗi ngày
        if listening:
            listen_link = f"{base_url}/today?day={day}&slot=morning#listening"
            sections_html.append(
                f"""
                <div style="background:#ecfdf5;border:1px solid #a7f3d0;border-radius:18px;padding:16px;margin-bottom:14px;">
                  <div style="font-size:12px;font-weight:800;color:#047857;text-transform:uppercase;letter-spacing:0.4px;">🎧 Audio Luyện Nghe Đính Kèm · Part {listening['part']}</div>
                  <div style="font-size:15px;font-weight:800;color:#064e3b;margin-top:6px;">{_esc(listening['prompt'])}</div>
                  <div style="font-size:12px;color:#065f46;margin-top:4px;line-height:1.45;">{_esc(plan['listening_goal_note'])}</div>
                  <div style="margin-top:12px;">
                    <a href="{_esc(listen_link)}" style="display:inline-block;background:#059669;color:#ffffff;text-decoration:none;font-size:13px;font-weight:800;padding:10px 15px;border-radius:12px;">▶ Nghe &amp; Trả Lời Ngay</a>
                  </div>
                  {'<div style="font-size:11px;color:#047857;margin-top:8px;font-weight:600;">📎 Có đính kèm file MP3 nghe trực tiếp ngay trong Gmail!</div>' if attach_audio and plan.get("daily_listening_audio_file") else ''}
                </div>
                """
            )

        # 4. Từ vựng bổ trợ TOEIC Ngày N (rút gọn 4 thẻ + link mở trọn bộ)
        t_slice = today_cards[:4]
        t_cards_str = "".join(
            _render_flashcard_block(v, base_url, f"Từ vựng Ngày {day}", "#dbeafe", "#1d4ed8")
            for v in t_slice
        )
        sections_html.append(
            f"""
            <div style="margin-bottom:16px;">
              <div style="font-size:14px;font-weight:800;color:#1e40af;margin-bottom:8px;">🃏 Từ Vựng Nền Ngày {day} ({len(today_cards)} từ — xem nhanh {len(t_slice)} thẻ)</div>
              {t_cards_str}
              <a href="{_esc(vocab_url)}" style="display:block;text-align:center;background:#eff6ff;color:#1d4ed8;text-decoration:none;font-size:13px;font-weight:800;padding:11px;border-radius:12px;border:1px solid #bfdbfe;">Mở trọn bộ {len(today_cards)} Từ vựng Ngày {day} có Audio →</a>
            </div>
            """
        )

        if grammar_theory:
            sections_html.append(
                f"""
                <div style="background:#f5f3ff;border:1px solid #ddd6fe;border-radius:16px;padding:14px 16px;margin-bottom:14px;">
                  <div style="font-size:12px;font-weight:800;color:#6d28d9;">📘 Ngữ Pháp Chuẩn Bị Cho Ca Chiều 15h · {_esc(grammar_theory['topic'])}</div>
                  <div style="font-size:12px;color:#3b0764;margin-top:4px;line-height:1.45;">{_esc(grammar_theory['summary_vi'])}</div>
                  <div style="margin-top:10px;">
                    <a href="{_esc(grammar_url)}" style="display:inline-block;background:#6d28d9;color:#ffffff;text-decoration:none;font-size:12px;font-weight:800;padding:9px 14px;border-radius:10px;">📘 Xem Công Thức &amp; 200+ Câu →</a>
                  </div>
                </div>
                """
            )

    elif slot_key == "noon":
        # Ca Trưa 12:00 (30p): Luyện Nói Phản Xạ (Reflex) & Shadowing Cuộc sống / IT
        if daily_comm:
            reflex_list = (daily_comm.get("focus_phrases") or [])[:5]
            reflex_html = "".join(
                _render_comm_phrase_card(
                    p,
                    base_url,
                    comm_reflex_url,
                    f"⚡ Phản xạ #{i} · {comm_cat_label}",
                    "#fef3c7",
                    "#b45309",
                    show_answer=False,
                )
                for i, p in enumerate(reflex_list, start=1)
            )
            sections_html.append(
                f"""
                <div style="margin-bottom:16px;">
                  <div style="background:#fffbeb;border:2px solid #f59e0b;border-radius:18px;padding:15px 16px;margin-bottom:10px;">
                    <div style="font-size:11px;font-weight:800;color:#b45309;text-transform:uppercase;">⚡ LUYỆN NÓI PHẢN XẠ 12H (30 PHÚT) · {_esc(comm_cat_label)}</div>
                    <div style="font-size:17px;font-weight:900;color:#0f172a;margin-top:4px;">{_esc(daily_comm['title_vi'])}</div>
                    <div style="font-size:12px;color:#78350f;margin-top:4px;line-height:1.45;">Đọc tình huống tiếng Việt + từ khóa bên dưới, tự bật ra câu tiếng Anh trong 5 giây rồi bấm Micro AI chấm phát âm!</div>
                    <div style="margin-top:12px;">
                      <a href="{_esc(comm_reflex_url)}" style="display:inline-block;background:#d97706;color:#ffffff;text-decoration:none;font-size:13px;font-weight:800;padding:10px 14px;border-radius:11px;margin-right:6px;">🎙️ Bật Chế Độ Nói Phản Xạ</a>
                      <a href="{_esc(comm_dialogue_url)}" style="display:inline-block;background:#ffffff;color:#b45309;text-decoration:none;font-size:12px;font-weight:800;padding:9px 12px;border-radius:11px;border:1px solid #fcd34d;">🎧 Shadowing Hội Thoại</a>
                    </div>
                  </div>
                  {reflex_html}
                </div>
                """
            )
        recall_pool = (today_cards[:3] + yesterday_cards[:2])[:4]
        cards_str = "".join(
            _render_flashcard_block(v, base_url, "Nhắc nhanh 12h", "#dbeafe", "#1d4ed8")
            for v in recall_pool
        )
        sections_html.append(
            f"""
            <div style="margin-bottom:14px;">
              <div style="font-size:13px;font-weight:800;color:#1e40af;margin-bottom:8px;">🃏 5 Phút Nhắc Nhanh Từ Vựng &amp; IPA</div>
              {cards_str}
              <div style="margin-top:8px;">
                <a href="{_esc(vocab_url)}" style="display:inline-block;background:#eff6ff;color:#1d4ed8;text-decoration:none;font-size:12px;font-weight:800;padding:9px 12px;border-radius:10px;border:1px solid #bfdbfe;margin-right:6px;">🃏 Mở Flashcard Ngày {day}</a>
                <a href="{_esc(speaking_url)}" style="display:inline-block;background:#f3e8ff;color:#6b21a8;text-decoration:none;font-size:12px;font-weight:800;padding:9px 12px;border-radius:10px;border:1px solid #e9d5ff;">🎙️ Luyện Âm IPA</a>
              </div>
            </div>
            """
        )

    elif slot_key == "afternoon":
        blocks = plan.get("afternoon_blocks") or []
        blocks_html = "".join(
            f"<a href='{_esc(base_url + b['target_link'])}' style='display:block;text-decoration:none;background:#f8fafc;border:1px solid #cbd5e1;border-radius:14px;padding:11px 14px;margin-top:8px;'>"
            f"<div style='font-size:11px;font-weight:800;color:#047857;'>{_esc(b['time'])} · {_esc(b['skill'])} ({b['duration_min']}p) →</div>"
            f"<div style='font-size:13px;font-weight:800;color:#0f172a;margin-top:3px;'>{_esc(b['title'])}</div>"
            f"</a>"
            for b in blocks
        )
        target_vol = mission.get("target_volume") or "120 phút luyện thi chuẩn ETS 2026 (> 750)"
        sections_html.append(
            f"""
            <div style="background:#ffffff;border:2px solid #10b981;border-radius:20px;padding:18px;margin-bottom:16px;">
              <span style="display:inline-block;background:#d1fae5;color:#047857;font-size:11px;font-weight:800;padding:4px 10px;border-radius:999px;">{_esc(mission['badge'])} · 15:00–17:00 (2 TIẾNG CHUYÊN BIỆT TOEIC)</span>
              <div style="font-size:20px;font-weight:900;color:#0f172a;margin-top:10px;line-height:1.3;">{_esc(mission['title'])}</div>
              <div style="font-size:13px;color:#475569;margin-top:6px;line-height:1.5;">{_esc(mission['subtitle'])}</div>
              <div style="font-size:12px;font-weight:800;color:#065f46;background:#ecfdf5;border-radius:10px;padding:8px 12px;margin-top:10px;">🎯 Khối lượng target: {_esc(target_vol)}</div>
              {blocks_html}
              <div style="margin-top:14px;">
                <a href="{_esc(mission_url)}" style="display:block;text-align:center;background:#059669;color:#ffffff;text-decoration:none;font-size:15px;font-weight:800;padding:14px 18px;border-radius:14px;">🎯 Bắt Đầu Ca Ôn TOEIC 15h–17h Ngay</a>
              </div>
              <div style="margin-top:10px;text-align:center;">
                <a href="{_esc(speaking_url)}" style="display:inline-block;background:#f3e8ff;color:#6b21a8;text-decoration:none;font-size:12px;font-weight:800;padding:8px 12px;border-radius:10px;margin:2px;">🎙️ TOEIC Nói Q1–11</a>
                <a href="{_esc(writing_url)}" style="display:inline-block;background:#e0e7ff;color:#3730a3;text-decoration:none;font-size:12px;font-weight:800;padding:8px 12px;border-radius:10px;margin:2px;">✍️ TOEIC Viết Q1–8</a>
                <a href="{_esc(practice_url)}" style="display:inline-block;background:#dbeafe;color:#1e40af;text-decoration:none;font-size:12px;font-weight:800;padding:8px 12px;border-radius:10px;margin:2px;">📚 Kho 200 Đề</a>
              </div>
            </div>
            """
        )
        if listening:
            sections_html.append(
                f"""
                <div style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:16px;padding:14px 16px;margin-bottom:14px;">
                  <div style="font-size:12px;font-weight:800;color:#334155;">🎧 Kèm Audio Khởi Động Tai Trước Khi Giải Đề · Part {listening['part']}</div>
                  <div style="font-size:13px;color:#475569;margin-top:4px;">{_esc(listening['prompt'])}</div>
                </div>
                """
            )

    else:  # evening 22:00 bedtime review: Giao tiếp Cuộc sống / IT + Nghe thư giãn + Ngữ pháp nhẹ
        if daily_comm:
            ev_phrases = (daily_comm.get("focus_phrases") or [])[:5]
            ev_comm_html = "".join(
                _render_comm_phrase_card(
                    p,
                    base_url,
                    comm_reflex_url,
                    f"🌙 Chốt phản xạ tối · {comm_cat_label}",
                    "#ede9fe",
                    "#6d28d9",
                    show_answer=True,
                )
                for p in ev_phrases
            )
            sections_html.append(
                f"""
                <div style="margin-bottom:16px;">
                  <div style="font-size:14px;font-weight:800;color:#5b21b6;margin-bottom:8px;">🌙 Chốt 5 Mẫu Câu Giao Tiếp Trước Khi Ngủ ({_esc(daily_comm['title_vi'])})</div>
                  {ev_comm_html}
                  <a href="{_esc(comm_dialogue_url)}" style="display:block;text-align:center;background:#ede9fe;color:#5b21b6;text-decoration:none;font-size:13px;font-weight:800;padding:11px;border-radius:12px;border:1px solid #ddd6fe;">🎧 Nghe Lại Hội Thoại Bản Xứ (Sóng Theta 6Hz) →</a>
                </div>
                """
            )

        if grammar_theory and grammar_qs:
            q_items_html = ""
            for idx, gq in enumerate(grammar_qs[:3], start=1):
                opts = gq.get("options") or {}
                opts_str = " · ".join(f"<b>{k}</b>. {_esc(v)}" for k, v in opts.items())
                q_items_html += f"""
                <div style="background:#ffffff;border:1px solid #ddd6fe;border-radius:12px;padding:12px;margin-top:8px;">
                  <div style="font-size:13px;font-weight:700;color:#1e1b4b;">Câu {idx}: {_esc(gq['prompt'])}</div>
                  <div style="font-size:12px;color:#475569;margin-top:4px;line-height:1.5;">{opts_str}</div>
                  <div style="font-size:12px;color:#6d28d9;margin-top:6px;font-weight:700;">Đáp án: {_esc(gq['correct_option'])} — {_esc(gq['explanation_vi'])}</div>
                </div>
                """
            sections_html.append(
                f"""
                <div style="background:#f5f3ff;border:1px solid #ddd6fe;border-radius:18px;padding:14px 16px;margin-bottom:14px;">
                  <div style="font-size:13px;font-weight:800;color:#6d28d9;">📘 Củng Cố 3 Câu Ngữ Pháp Nhẹ: {_esc(grammar_theory['topic'])}</div>
                  <div style="font-size:12px;color:#4c1d95;margin-top:4px;">Bẫy hay gặp: {_esc(grammar_theory['traps_vi'])}</div>
                  {q_items_html}
                  <div style="margin-top:10px;">
                    <a href="{_esc(grammar_url)}" style="display:inline-block;background:#6d28d9;color:#ffffff;text-decoration:none;font-size:12px;font-weight:800;padding:9px 14px;border-radius:10px;">📘 Ôn thêm Ngữ pháp chuyên đề →</a>
                  </div>
                </div>
                """
            )
        if listening:
            sections_html.append(
                f"""
                <div style="background:#ecfdf5;border:1px solid #a7f3d0;border-radius:16px;padding:14px 16px;margin-bottom:14px;">
                  <div style="font-size:12px;font-weight:800;color:#047857;">🎧 Nghe Thư Giãn 1 Đoạn Audio Trước Khi Ngủ</div>
                  <div style="font-size:13px;color:#064e3b;margin-top:4px;">{_esc(listening['prompt'])}</div>
                  <div style="margin-top:10px;">
                    <a href="{_esc(today_url)}#listening" style="display:inline-block;background:#059669;color:#ffffff;text-decoration:none;font-size:13px;font-weight:800;padding:10px 14px;border-radius:10px;">▶ Mở Audio &amp; Transcript</a>
                  </div>
                </div>
                """
            )

    body_content = "\n".join(sections_html)
    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1.0" />
  <title>{_esc(subject)}</title>
</head>
<body style="margin:0;padding:0;background:#f1f5f9;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#0f172a;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#f1f5f9;padding:14px 8px;">
    <tr>
      <td align="center">
        <div style="max-width:480px;width:100%;margin:0 auto;text-align:left;">
          <!-- Header Card -->
          <div style="background:linear-gradient(135deg,#1e3a8a,#2563eb);border-radius:20px;padding:18px 18px;color:#ffffff;margin-bottom:14px;">
            <div style="display:inline-block;background:{meta['badge_bg']};color:{meta['badge_fg']};font-size:11px;font-weight:800;padding:4px 10px;border-radius:999px;">
              {meta['emoji']} {_esc(meta['time_label'])} · NGÀY {day}/120
            </div>
            <div style="font-size:20px;font-weight:900;margin-top:10px;line-height:1.25;">{_esc(plan['focus_title'])}</div>
            <div style="font-size:13px;color:#dbeafe;margin-top:6px;line-height:1.45;">{_esc(plan['focus_subtitle'])}</div>
            <div style="margin-top:14px;">
              <a href="{_esc(comm_reflex_url if slot_key in ('morning','noon','evening') else mission_url)}" style="display:block;text-align:center;background:#ffffff;color:#1d4ed8;text-decoration:none;font-size:15px;font-weight:900;padding:13px 16px;border-radius:14px;">🚀 {'Vào Luyện Nghe & Nói Phản Xạ Ngay' if slot_key in ('morning','noon','evening') else 'Vào Ca Ôn TOEIC 15h–17h Ngay'}</a>
            </div>
          </div>

          {body_content}

          <!-- Footer Schedule Strip -->
          <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:16px;padding:14px 16px;font-size:12px;color:#475569;line-height:1.65;">
            <div style="font-weight:800;color:#0f172a;margin-bottom:4px;">⏱ Nhịp học 4 khung giờ &amp; Link nhanh hôm nay</div>
            • <a href="{_esc(comm_url)}" style="color:#1d4ed8;font-weight:700;text-decoration:none;"><b>07:00 (30p):</b> Giao tiếp {_esc(comm_cat_label)} — Từ khóa &amp; Mẫu câu</a><br/>
            • <a href="{_esc(comm_reflex_url)}" style="color:#b45309;font-weight:700;text-decoration:none;"><b>12:00 (30p):</b> Luyện Nói Phản Xạ &amp; Shadowing {_esc(comm_cat_label)}</a><br/>
            • <a href="{_esc(mission_url)}" style="color:#047857;font-weight:700;text-decoration:none;"><b>15:00–17:00 (2h):</b> {_esc(mission['title'])}</a><br/>
            • <a href="{_esc(today_url)}" style="color:#6d28d9;font-weight:700;text-decoration:none;"><b>22:00 (30p):</b> Chốt Phản Xạ Trước Ngủ &amp; Nghe thư giãn</a>
          </div>
          <div style="text-align:center;font-size:11px;color:#94a3b8;padding:12px 6px;">
            Aevum English &amp; TOEIC &gt; 750 Studio · Giao tiếp Cuộc Sống/IT + Luyện thi TOEIC 120 ngày
          </div>
        </div>
      </td>
    </tr>
  </table>
</body>
</html>"""

    plain_lines = [
        f"{subject} ({plan['date_vn']})",
        plan["focus_subtitle"],
        f"Mo bai hoc ngay: {today_url}",
        "",
        f"Tu moi hom nay ({len(today_cards)} tu):",
        *[f"- {v['word']} {v.get('ipa', '')}: {v['meaning_vi']}" for v in today_cards[:8]],
        "",
        f"Nhiem vu 15:00: {mission['title']} -> {mission_url}",
    ]

    return {
        "slot": slot_key,
        "study_day": day,
        "focus_type": plan["focus_type"],
        "subject": subject,
        "html": html_doc,
        "text": "\n".join(plain_lines),
        "audio_file_path": plan.get("daily_listening_audio_file", "") if attach_audio else "",
    }


def _send_via_smtp(
    smtp_host: str,
    smtp_port: int,
    smtp_user: str,
    smtp_password: str,
    recipient: str,
    subject: str,
    html_body: str,
    text_body: str,
    audio_file_path: str = "",
    study_day: int = 1,
) -> bool:
    msg = MIMEMultipart("mixed")
    msg["Subject"] = subject
    msg["From"] = formataddr(("TOEIC 650+ Coach", smtp_user))
    msg["To"] = recipient

    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(text_body, "plain", "utf-8"))
    alt.attach(MIMEText(html_body, "html", "utf-8"))
    msg.attach(alt)

    attached = False
    if audio_file_path:
        p = Path(audio_file_path)
        if p.exists() and p.is_file() and p.stat().st_size < 10 * 1024 * 1024:
            part = MIMEAudio(p.read_bytes(), _subtype="mpeg")
            part.add_header(
                "Content-Disposition",
                "attachment",
                filename=f"toeic650_day{study_day:02d}_listening.mp3",
            )
            msg.attach(part)
            attached = True

    ctx = ssl.create_default_context(cafile=certifi.where())
    if int(smtp_port) == 465:
        with smtplib.SMTP_SSL(smtp_host, int(smtp_port), timeout=20, context=ctx) as server:
            server.login(smtp_user, smtp_password)
            server.sendmail(smtp_user, [recipient], msg.as_string())
    else:
        with smtplib.SMTP(smtp_host, int(smtp_port), timeout=20) as server:
            server.ehlo()
            server.starttls(context=ctx)
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.sendmail(smtp_user, [recipient], msg.as_string())
    return attached


def send_and_log_reminder(
    conn: sqlite3.Connection,
    slot: str = "morning",
    day_override: int | None = None,
    to_email_override: str = "",
) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM reminder_settings WHERE id = 1").fetchone()
    if not row:
        return {"ok": False, "status": "failed", "error": "Chưa khởi tạo bảng cấu hình reminder_settings"}
    cfg = dict(row)

    recipient = (to_email_override or cfg.get("recipient_email") or cfg.get("smtp_user") or "").strip()
    smtp_host = (cfg.get("smtp_host") or "smtp.gmail.com").strip()
    smtp_port = int(cfg.get("smtp_port") or 587)
    smtp_user = (cfg.get("smtp_user") or "").strip()
    smtp_password = (cfg.get("smtp_password") or "").strip()

    rendered = render_reminder_email(conn, slot=slot, day_override=day_override)
    sent_date = vn_now().strftime("%Y-%m-%d")
    log_id = f"rem_{uuid.uuid4().hex[:12]}"

    if not recipient or not smtp_user or not smtp_password:
        err = "Chưa nhập đủ Email nhận, SMTP User hoặc Gmail App Password trong phần Cài đặt Nhắc Email."
        conn.execute(
            """
            INSERT INTO reminder_logs (
                id, sent_date, slot, study_day, focus_type, recipient_email, subject, status, error_message, audio_attached
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'skipped', ?, 0)
            """,
            (
                log_id,
                sent_date,
                rendered["slot"],
                rendered["study_day"],
                rendered["focus_type"],
                recipient,
                rendered["subject"],
                err,
            ),
        )
        conn.commit()
        return {"ok": False, "status": "skipped", "error": err, "log_id": log_id}

    try:
        attached = _send_via_smtp(
            smtp_host=smtp_host,
            smtp_port=smtp_port,
            smtp_user=smtp_user,
            smtp_password=smtp_password,
            recipient=recipient,
            subject=rendered["subject"],
            html_body=rendered["html"],
            text_body=rendered["text"],
            audio_file_path=rendered["audio_file_path"],
            study_day=rendered["study_day"],
        )
        conn.execute(
            """
            INSERT INTO reminder_logs (
                id, sent_date, slot, study_day, focus_type, recipient_email, subject, status, error_message, audio_attached
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'sent', '', ?)
            """,
            (
                log_id,
                sent_date,
                rendered["slot"],
                rendered["study_day"],
                rendered["focus_type"],
                recipient,
                rendered["subject"],
                1 if attached else 0,
            ),
        )
        conn.commit()
        return {
            "ok": True,
            "status": "sent",
            "log_id": log_id,
            "recipient": recipient,
            "subject": rendered["subject"],
            "study_day": rendered["study_day"],
            "audio_attached": attached,
        }
    except smtplib.SMTPAuthenticationError:
        err = "Xác thực SMTP thất bại: Hãy kiểm tra Gmail App Password (16 ký tự) thay vì mật khẩu thường."
    except Exception as exc:
        err = f"Lỗi gửi SMTP: {exc}"

    conn.execute(
        """
        INSERT INTO reminder_logs (
            id, sent_date, slot, study_day, focus_type, recipient_email, subject, status, error_message, audio_attached
        ) VALUES (?, ?, ?, ?, ?, ?, ?, 'failed', ?, 0)
        """,
        (
            log_id,
            sent_date,
            rendered["slot"],
            rendered["study_day"],
            rendered["focus_type"],
            recipient,
            rendered["subject"],
            err,
        ),
    )
    conn.commit()
    return {"ok": False, "status": "failed", "error": err, "log_id": log_id}


def run_due_reminders_once(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Kiểm tra xem ở thời điểm hiện tại (giờ VN UTC+7) có khung giờ nào đến hạn mà hôm nay chưa gửi."""
    row = conn.execute("SELECT * FROM reminder_settings WHERE id = 1").fetchone()
    if not row:
        return []
    cfg = dict(row)
    if not cfg.get("enabled"):
        return []
    if not (cfg.get("smtp_user") and cfg.get("smtp_password") and (cfg.get("recipient_email") or cfg.get("smtp_user"))):
        return []

    now = vn_now()
    today_str = now.strftime("%Y-%m-%d")
    now_minutes = now.hour * 60 + now.minute
    results: list[dict[str, Any]] = []

    slots = [
        ("morning", bool(cfg.get("morning_enabled", 1)), cfg.get("morning_time") or "07:00"),
        ("noon", bool(cfg.get("noon_enabled", 1)), cfg.get("noon_time") or "12:00"),
        ("afternoon", bool(cfg.get("afternoon_enabled", 1)), cfg.get("afternoon_time") or "15:00"),
        ("evening", bool(cfg.get("evening_enabled", 1)), cfg.get("evening_time") or "22:00"),
    ]
    for slot_key, is_on, time_str in slots:
        if not is_on:
            continue
        try:
            hh, mm = [int(x) for x in str(time_str).strip().split(":")[:2]]
            slot_minutes = hh * 60 + mm
        except ValueError:
            continue

        # Cửa sổ kích hoạt 0..5 phút sau giờ hẹn để không bỏ lỡ nhịp kiểm tra
        if 0 <= (now_minutes - slot_minutes) <= 5:
            already = conn.execute(
                "SELECT id FROM reminder_logs WHERE sent_date = ? AND slot = ? AND status = 'sent' LIMIT 1",
                (today_str, slot_key),
            ).fetchone()
            if not already:
                res = send_and_log_reminder(conn, slot=slot_key)
                results.append(res)
    return results
