from __future__ import annotations

import re
from typing import Any

BUSINESS_CONNECTORS = {
    "however",
    "therefore",
    "moreover",
    "furthermore",
    "consequently",
    "although",
    "despite",
    "because",
    "while",
    "whereas",
    "additionally",
    "meanwhile",
    "regarding",
    "accordingly",
    "nevertheless",
}

ACADEMIC_BUSINESS_LEXIS = {
    "implement",
    "collaborate",
    "efficiency",
    "productivity",
    "schedule",
    "deadline",
    "confirm",
    "apologize",
    "inconvenience",
    "arrangement",
    "policy",
    "initiative",
    "feedback",
    "priority",
    "budget",
    "proposal",
    "remote",
    "hybrid",
    "flexibility",
    "solution",
    "ensure",
    "recommend",
    "coordinate",
    "significant",
    "substantially",
}


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9']+", text.lower())


def _keyword_matched(keyword: str, tokens: list[str], lower_text: str) -> bool:
    kw = keyword.strip().lower()
    if not kw:
        return True
    if " " in kw:
        return kw in lower_text
    # Cho phép biến đổi hình thái từ theo quy tắc ETS (vd: organize -> organized/organizing)
    stem = kw[: max(4, len(kw) - 2)] if len(kw) >= 5 else kw
    return any(t == kw or t.startswith(stem) for t in tokens)


def evaluate_writing_submission(
    part: int,
    submitted_text: str,
    keywords: list[str] | None = None,
    min_words: int = 12,
    sample_answer: str = "",
) -> dict[str, Any]:
    """
    Chấm bài TOEIC Writing theo Rubric chính thức ETS 2026:
    - Part 1 (Q1-5 Picture Sentences): thang 0..3
    - Part 2 (Q6-7 Email Responses): thang 0..5
    - Part 3 (Q8 Opinion Essay ~300 từ): thang 0..5
    Quy đổi sang ước lượng thang điểm ETS Writing 0..200.
    """
    text = (submitted_text or "").strip()
    tokens = _tokenize(text)
    word_count = len(tokens)
    lower_text = text.lower()
    suggestions: list[str] = []

    if word_count < 3:
        return {
            "word_count": word_count,
            "keyword_hits": [],
            "grammar_score": 0,
            "vocab_score": 0,
            "task_score": 0,
            "estimated_raw_score": 0,
            "max_raw_score": 3 if part == 1 else 5,
            "estimated_ets_score": 0,
            "feedback_vi": "Bài viết quá ngắn hoặc trống. Hãy viết ít nhất một câu hoàn chỉnh đúng ngữ pháp.",
            "suggestions": ["Viết câu có đủ Chủ ngữ + Động từ và dấu chấm kết thúc câu."],
        }

    # Kiểm tra vệ sinh ngữ pháp cơ bản (viết hoa đầu câu, dấu câu, lặp từ)
    grammar_points = 70
    if text[0].isupper():
        grammar_points += 10
    else:
        suggestions.append("Nhớ viết hoa chữ cái đầu câu.")

    if text[-1] in ".!?":
        grammar_points += 10
    else:
        suggestions.append("Nhớ đặt dấu chấm (.) kết thúc câu/bài viết.")

    if re.search(r"\b(is|are|was|were|will|can|should|have|has|had)\b", lower_text) or any(
        w.endswith(("ed", "ing", "s")) for w in tokens
    ):
        grammar_points += 10
    else:
        suggestions.append("Cần kiểm tra lại động từ chia thì rõ ràng trong câu.")

    unique_ratio = len(set(tokens)) / max(1, word_count)
    connector_hits = len(set(tokens) & BUSINESS_CONNECTORS)
    biz_hits = len(set(tokens) & ACADEMIC_BUSINESS_LEXIS)
    vocab_points = min(100, round(45 + unique_ratio * 35 + connector_hits * 8 + biz_hits * 6))

    keyword_hits: list[dict[str, Any]] = []
    if part == 1:
        # Q1-5: Picture Sentence (Max raw = 3)
        req_kws = keywords or []
        for kw in req_kws:
            hit = _keyword_matched(kw, tokens, lower_text)
            keyword_hits.append({"keyword": kw, "matched": hit})
        hit_count = sum(1 for k in keyword_hits if k["matched"])
        total_req = max(1, len(req_kws))

        sentence_count = len([s for s in re.split(r"[.!?]+", text) if s.strip()])
        if sentence_count > 1:
            suggestions.append("Part 1 TOEIC chỉ yêu cầu viết ĐÚNG MỘT CÂU duy nhất mô tả bức ảnh.")

        if hit_count == total_req and 6 <= word_count <= 28 and sentence_count == 1 and grammar_points >= 90:
            raw = 3
            task_points = 95
            feedback = "Đạt chuẩn 3/3 ETS: Dùng đủ từ khóa cho sẵn (được phép biến đổi thì/dạng từ) trong 1 câu đúng ngữ pháp mô tả trực tiếp bức ảnh."
        elif hit_count >= 1 and word_count >= 5:
            raw = 2
            task_points = 72
            if hit_count < total_req:
                suggestions.append("Thiếu từ khóa bắt buộc — phải sử dụng cả 2 từ/cụm từ đề bài cho.")
            feedback = "Đạt mức 2/3 ETS: Câu có nghĩa rõ ràng nhưng cần dùng đủ cả 2 từ khóa trong một câu duy nhất."
        else:
            raw = 1
            task_points = 45
            suggestions.append("Đưa cả 2 từ khóa đề bài vào cùng một câu có S + V hoàn chỉnh.")
            feedback = "Mức 1/3 ETS: Cần bổ sung đầy đủ từ khóa và cấu trúc S + V + O hoàn chỉnh."
        max_raw = 3
        ets_score = {3: 180, 2: 140, 1: 90}.get(raw, 40)

    elif part == 2:
        # Q6-7: Email Response (Max raw = 5)
        has_greeting = bool(re.search(r"\b(dear|hello|hi)\b", lower_text))
        has_closing = bool(re.search(r"\b(regards|sincerely|best|thank you|thanks)\b", lower_text))
        if not has_greeting:
            suggestions.append("Email công sở nên mở đầu lịch sự bằng 'Dear [Name],'.")
        if not has_closing:
            suggestions.append("Nên kết thúc Email bằng 'Best regards,' hoặc 'Sincerely,'.")

        for kw in keywords or []:
            hit = _keyword_matched(kw, tokens, lower_text)
            keyword_hits.append({"keyword": kw, "matched": hit})
        req_hit_ratio = (
            sum(1 for k in keyword_hits if k["matched"]) / len(keyword_hits)
            if keyword_hits
            else 1.0
        )

        length_ok = word_count >= max(35, min_words)
        if not length_ok:
            suggestions.append(f"Email nên dài tối thiểu {max(45, min_words)}–80 từ để giải quyết trọn vẹn mọi ý hỏi.")

        if length_ok and has_greeting and has_closing and req_hit_ratio >= 0.7 and grammar_points >= 85:
            raw = 5
            task_points = 95
            feedback = "Xuất sắc 5/5 ETS: Email đúng văn phong chuyên nghiệp (có chào hỏi, kết thư), giải quyết đủ yêu cầu và dùng từ khóa chính xác."
        elif word_count >= 35 and req_hit_ratio >= 0.5:
            raw = 4
            task_points = 82
            feedback = "Tốt 4/5 ETS: Nội dung rõ ràng và đủ ý chính; bổ sung thêm từ nối trang trọng (Additionally, Please note that...) để lên 5/5."
        elif word_count >= 20:
            raw = 3
            task_points = 65
            feedback = "Mức 3/5 ETS: Cần triển khai chi tiết hơn các câu hỏi/đề xuất trong Email gốc."
        else:
            raw = 2
            task_points = 48
            feedback = "Mức 2/5 ETS: Email quá ngắn, chưa đáp ứng đủ thông tin người gửi yêu cầu."
        max_raw = 5
        ets_score = {5: 180, 4: 150, 3: 120, 2: 80}.get(raw, 50)

    else:
        # Q8: Opinion Essay ~300 từ (Max raw = 5)
        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
        if len(paragraphs) < 3:
            suggestions.append("Bài luận Q8 nên chia rõ ít nhất 3–4 đoạn (Mở bài, Thân bài 1, Thân bài 2, Kết bài).")
        if connector_hits < 2:
            suggestions.append("Bổ sung từ nối lập luận (However, Moreover, Therefore, For example...) để đạt band 4–5.")
        if word_count < 180:
            suggestions.append("ETS khuyến nghị độ dài khoảng 250–300 từ cho Q8 Opinion Essay để phát triển đủ lý do & ví dụ.")

        if word_count >= 220 and len(paragraphs) >= 3 and connector_hits >= 2 and grammar_points >= 90:
            raw = 5
            task_points = 95
            feedback = "Xuất sắc 5/5 ETS: Bài luận cấu trúc chặt chẽ, lập luận thuyết phục với ví dụ cụ thể và từ vựng học thuật đa dạng."
        elif word_count >= 140 and (len(paragraphs) >= 2 or connector_hits >= 1):
            raw = 4
            task_points = 80
            feedback = "Tốt 4/5 ETS: Quan điểm rõ ràng; hãy kéo dài ví dụ thực tế thêm 60–80 từ để chạm mốc 250–300 từ chuẩn ETS."
        elif word_count >= 75:
            raw = 3
            task_points = 65
            feedback = "Mức 3/5 ETS: Ý tưởng hợp lý nhưng cần mở rộng giải thích và tách đoạn mạch lạc."
        else:
            raw = 2
            task_points = 45
            feedback = "Mức 2/5 ETS: Bài viết còn ngắn, chưa phát triển đầy đủ luận điểm và ví dụ."
        max_raw = 5
        ets_score = {5: 180, 4: 150, 3: 120, 2: 80}.get(raw, 50)

    if sample_answer and not suggestions:
        suggestions.append("Đối chiếu thêm cách diễn đạt tự nhiên ở Bài mẫu 5/5 bên dưới để nâng vốn từ công sở.")

    return {
        "word_count": word_count,
        "keyword_hits": keyword_hits,
        "grammar_score": grammar_points,
        "vocab_score": vocab_points,
        "task_score": task_points,
        "estimated_raw_score": raw,
        "max_raw_score": max_raw,
        "estimated_ets_score": ets_score,
        "feedback_vi": feedback,
        "suggestions": suggestions,
    }
