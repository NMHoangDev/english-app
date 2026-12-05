from __future__ import annotations

from typing import Any

# 36 câu Audio Nghe Chọn Từ (Listening Word-Pick / Minimal Pairs / Homophones / Endings)
# Người học nghe audio bản xứ đọc trọn câu và chọn đúng từ bị đục lỗ trong 4 từ phát âm na ná nhau.
AUDIO_WORD_PICK_ITEMS = [
    ("US_F", "The board decided to ______ the updated safety guidelines next month.", "adopt", {"A": "adapt", "B": "adopt", "C": "adept", "D": "aboard"}, "B", "Ban giám đốc quyết định thông qua/áp dụng bộ quy tắc an toàn cập nhật vào tháng tới.", "adopt /əˈdɑːpt/ (chấp nhận, thông qua) ≠ adapt /əˈdæpt/ (thích nghi), adept /əˈdept/ (thành thạo)."),
    ("UK_M", "Could you please ______ the flight itinerary before we issue the ticket?", "confirm", {"A": "conform", "B": "confirm", "C": "confer", "D": "confine"}, "B", "Bạn vui lòng xác nhận hành trình bay trước khi chúng tôi xuất vé được không?", "confirm (xác nhận) ≠ conform (tuân theo), confer (trao đổi/phong tặng)."),
    ("AU_M", "Please store the extra ______ inside the supply cabinet on the third floor.", "stationery", {"A": "stationary", "B": "stationery", "C": "statuary", "D": "sanctuary"}, "B", "Vui lòng cất văn phòng phẩm dư vào tủ vật tư ở tầng ba.", "stationery (e: giấy bút văn phòng phẩm) đọc giống hệt stationary (a: đứng yên)."),
    ("CA_F", "The new traffic regulations will take ______ starting January first.", "effect", {"A": "affect", "B": "effect", "C": "effort", "D": "infect"}, "B", "Quy định giao thông mới sẽ bắt đầu có hiệu lực từ ngày 1 tháng Giêng.", "Cụm cố định 'take effect' (có hiệu lực - danh từ) ≠ affect (động từ: tác động)."),
    ("US_M", "She received a warm ______ from the regional director on her presentation.", "compliment", {"A": "complement", "B": "compliment", "C": "complaint", "D": "compliance"}, "B", "Cô ấy nhận được lời khen nồng nhiệt từ giám đốc khu vực về bài thuyết trình.", "compliment (i: lời khen) ≠ complement (e: phần bổ sung), complaint (phàn nàn)."),
    ("UK_F", "All ______ files must remain strictly confidential in the HR office.", "personnel", {"A": "personal", "B": "personnel", "C": "personality", "D": "personally"}, "B", "Mọi hồ sơ nhân sự phải được bảo mật tuyệt đối tại phòng Nhân sự.", "personnel /ˌpɜːrsəˈnel/ (nhân sự - nhấn âm 3) ≠ personal /ˈpɜːrsənl/ (cá nhân - nhấn âm 1)."),
    ("US_F", "Remember to keep your itemized ______ for travel reimbursement.", "receipt", {"A": "recipe", "B": "receipt", "C": "receive", "D": "recent"}, "B", "Hãy nhớ giữ lại hóa đơn chi tiết để được hoàn công tác phí.", "receipt /rɪˈsiːt/ (câm chữ p: hóa đơn) ≠ recipe /ˈresəpi/ (công thức nấu ăn)."),
    ("AU_F", "Several passengers are already ______ the express train to Boston.", "aboard", {"A": "abroad", "B": "aboard", "C": "broad", "D": "board"}, "B", "Một số hành khách đã lên trên chuyến tàu tốc hành đi Boston rồi.", "aboard (ở trên tàu/xe/máy bay) ≠ abroad (ở nước ngoài)."),
    ("CA_M", "The manager asked us to ______ the client's shipping address immediately.", "verify", {"A": "vary", "B": "verify", "C": "clarify", "D": "terrify"}, "B", "Quản lý yêu cầu chúng tôi xác minh ngay địa chỉ giao hàng của khách.", "verify (xác minh tính đúng đắn) ≠ vary (thay đổi đa dạng), clarify (làm rõ)."),
    ("US_M", "We plan to ______ our warehouse capacity by thirty percent this autumn.", "expand", {"A": "expend", "B": "expand", "C": "expect", "D": "extend"}, "B", "Chúng tôi dự định mở rộng sức chứa kho thêm 30% vào mùa thu này.", "expand (mở rộng quy mô/diện tích) ≠ expend (tiêu tốn), expect (kỳ vọng)."),
    ("UK_M", "Your generous donation will greatly ______ the community center.", "benefit", {"A": "benefit", "B": "benefited", "C": "beneficial", "D": "benevolent"}, "A", "Khoản quyên góp hào phóng của bạn sẽ mang lại lợi ích lớn cho trung tâm cộng đồng.", "Sau trợ động từ 'will greatly' cần động từ nguyên mẫu 'benefit'."),
    ("US_F", "Please attach a ______ copy of the signed contract to your email.", "scanned", {"A": "scan", "B": "scanned", "C": "scandal", "D": "scant"}, "B", "Vui lòng đính kèm bản quét của hợp đồng đã ký vào email của bạn.", "Chú ý âm cuối '-ed' (/skænd/) mang nghĩa bị động 'bản đã được scan'."),
    ("AU_M", "The marketing team worked late to meet Friday's strict ______.", "deadline", {"A": "headline", "B": "deadline", "C": "guideline", "D": "sideline"}, "B", "Đội tiếp thị đã làm muộn để kịp hạn chót khắt khe vào thứ Sáu.", "deadline (hạn chót) ≠ headline (tiêu đề báo), guideline (hướng dẫn)."),
    ("CA_F", "Customers who ______ early can reserve front-row seats for the seminar.", "register", {"A": "resist", "B": "register", "C": "resign", "D": "restore"}, "B", "Khách hàng đăng ký sớm có thể giữ chỗ hàng đầu cho hội thảo.", "register (đăng ký) ≠ resist (kháng cự), resign (từ chức)."),
    ("UK_F", "Our accounting software automatically calculates monthly ______ taxes.", "payroll", {"A": "patrol", "B": "payroll", "C": "parcel", "D": "panel"}, "B", "Phần mềm kế toán tự động tính thuế bảng lương hằng tháng.", "payroll /ˈpeɪroʊl/ (bảng lương) ≠ patrol (tuần tra), parcel (bưu kiện)."),
    ("US_M", "The hotel offers a ______ breakfast buffet for all conference guests.", "complimentary", {"A": "complementary", "B": "complimentary", "C": "elementary", "D": "commentary"}, "B", "Khách sạn phục vụ tiệc sáng miễn phí cho toàn bộ khách dự hội nghị.", "complimentary (miễn phí - rất hay thi TOEIC!) ≠ complementary (bổ sung cho nhau)."),
    ("US_F", "Heavy snow forced the airline to ______ all morning departures.", "cancel", {"A": "counsel", "B": "cancel", "C": "conceal", "D": "council"}, "B", "Tuyết rơi dày buộc hãng hàng không hủy mọi chuyến cất cánh buổi sáng.", "cancel (hủy bỏ) ≠ counsel (khuyên nhủ/luật sư), council (hội đồng), conceal (che giấu)."),
    ("AU_F", "Dr. Lin is widely recognized as an ______ on renewable energy.", "expert", {"A": "export", "B": "expert", "C": "expect", "D": "excerpt"}, "B", "Tiến sĩ Lin được công nhận rộng rãi là một chuyên gia về năng lượng tái tạo.", "expert (chuyên gia) ≠ export (xuất khẩu), excerpt (đoạn trích)."),
    ("CA_M", "Before signing the lease, carefully review every ______ in the document.", "clause", {"A": "cause", "B": "clause", "C": "close", "D": "claws"}, "B", "Trước khi ký hợp đồng thuê, hãy xem kỹ từng điều khoản trong văn bản.", "clause /klɔːz/ (điều khoản hợp đồng) ≠ cause /kɔːz/ (nguyên nhân)."),
    ("UK_M", "The laboratory upgraded its equipment to improve testing ______.", "precision", {"A": "decision", "B": "precision", "C": "provision", "D": "permission"}, "B", "Phòng thí nghiệm nâng cấp thiết bị để cải thiện độ chính xác kiểm định.", "precision (độ chính xác) ≠ decision (quyết định), provision (điều khoản/cung cấp)."),
    ("US_M", "Please ______ the invoice number when transferring your payment.", "cite", {"A": "site", "B": "cite", "C": "sight", "D": "side"}, "B", "Vui lòng trích dẫn số hóa đơn khi chuyển khoản thanh toán.", "cite (trích dẫn/nêu số) đồng âm hoàn toàn với site (địa điểm/trang web) và sight (tầm nhìn)."),
    ("US_F", "A ______ of three directors will evaluate all grant applications.", "panel", {"A": "panel", "B": "penal", "C": "pencil", "D": "petal"}, "A", "Một hội đồng gồm ba giám đốc sẽ đánh giá toàn bộ hồ sơ xin tài trợ.", "panel (hội đồng/ban giám khảo) ≠ petal (cánh hoa)."),
    ("AU_M", "Our delivery drivers follow strict routes to minimize fuel ______.", "consumption", {"A": "assumption", "B": "consumption", "C": "presumption", "D": "resumption"}, "B", "Tài xế giao hàng đi đúng tuyến để giảm thiểu mức tiêu thụ nhiên liệu.", "consumption (sự tiêu thụ) ≠ assumption (giả định), resumption (sự tiếp tục lại)."),
    ("CA_F", "The keynote speaker gave a very ______ talk on sustainable architecture.", "inspiring", {"A": "expiring", "B": "inspiring", "C": "perspiring", "D": "conspiring"}, "B", "Diễn giả chính có bài nói truyền cảm hứng về kiến trúc bền vững.", "inspiring (truyền cảm hứng) ≠ expiring (hết hạn)."),
    ("UK_F", "You can request a seat ______ at the check-in counter or online.", "upgrade", {"A": "update", "B": "upgrade", "C": "uphold", "D": "upright"}, "B", "Bạn có thể yêu cầu nâng hạng ghế tại quầy làm thủ tục hoặc trực tuyến.", "upgrade (nâng cấp/nâng hạng) ≠ update (cập nhật thông tin)."),
    ("US_M", "The museum will ______ rare photographs from the nineteenth century.", "exhibit", {"A": "inhibit", "B": "exhibit", "C": "prohibit", "D": "habit"}, "B", "Bảo tàng sẽ trưng bày các bức ảnh quý từ thế kỷ 19.", "exhibit (trưng bày/triển lãm) ≠ inhibit (ức chế), prohibit (cấm)."),
    ("US_F", "Employees are encouraged to submit ______ for reducing office waste.", "proposals", {"A": "purposes", "B": "proposals", "C": "disposals", "D": "exposures"}, "B", "Nhân viên được khuyến khích gửi đề xuất nhằm giảm rác thải văn phòng.", "proposals (bản đề xuất) ≠ purposes (mục đích), disposals (sự xử lý bỏ)."),
    ("AU_F", "Please fasten your seat belt until the plane comes to a complete ______.", "halt", {"A": "halt", "B": "hold", "C": "half", "D": "hall"}, "A", "Vui lòng thắt dây an toàn cho tới khi máy bay dừng hẳn.", "come to a complete halt (dừng lại hoàn toàn) ≠ hold (cầm/giữ)."),
    ("CA_M", "Our customer support hotline operates twenty-four hours to ensure prompt ______.", "assistance", {"A": "resistance", "B": "assistance", "C": "persistence", "D": "existence"}, "B", "Đường dây hỗ trợ khách hàng hoạt động 24 giờ để đảm bảo trợ giúp kịp thời.", "assistance (sự hỗ trợ) ≠ resistance (sự kháng cự), persistence (sự kiên trì)."),
    ("UK_M", "The committee will ______ next Tuesday to finalize the merger terms.", "convene", {"A": "convene", "B": "convey", "C": "convert", "D": "convince"}, "A", "Ủy ban sẽ triệu tập họp vào thứ Ba tới để chốt điều khoản sáp nhập.", "convene (triệu tập họp) ≠ convey (truyền đạt), convert (chuyển đổi)."),
    ("US_M", "Please notify the landlord thirty days in ______ before moving out.", "advance", {"A": "advice", "B": "advance", "C": "advent", "D": "adverse"}, "B", "Vui lòng thông báo trước cho chủ nhà 30 ngày trước khi chuyển đi.", "Cụm 'in advance' (trước) ≠ advice (lời khuyên)."),
    ("US_F", "The newly installed solar panels will ______ electricity bills significantly.", "reduce", {"A": "induce", "B": "reduce", "C": "deduce", "D": "produce"}, "B", "Các tấm pin mặt trời mới lắp sẽ giảm đáng kể hóa đơn tiền điện.", "reduce (cắt giảm) ≠ produce (sản xuất), deduce (suy luận)."),
    ("AU_M", "Mr. Sato received unanimous praise for his ______ leadership during the crisis.", "decisive", {"A": "deceptive", "B": "decisive", "C": "defensive", "D": "divisive"}, "B", "Ông Sato nhận lời khen đồng thuận nhờ khả năng lãnh đạo quyết đoán trong khủng hoảng.", "decisive (quyết đoán) ≠ deceptive (lừa dối), divisive (gây chia rẽ)."),
    ("CA_F", "Tickets for the charity concert are ______ exclusively at the box office.", "available", {"A": "valuable", "B": "available", "C": "avoidable", "D": "variable"}, "B", "Vé buổi hòa nhạc từ thiện chỉ được bán độc quyền tại phòng vé.", "available (có sẵn) ≠ valuable (có giá trị), variable (biến đổi)."),
    ("UK_F", "The technician checked the wiring to prevent any electrical ______.", "hazard", {"A": "hazard", "B": "harbor", "C": "harness", "D": "harvest"}, "A", "Kỹ thuật viên kiểm tra dây điện để ngăn chặn mọi nguy cơ chập cháy điện.", "hazard (mối nguy hiểm) ≠ harbor (bến cảng), harvest (thu hoạch)."),
    ("US_M", "All refund requests must be accompanied by an ______ invoice.", "original", {"A": "origin", "B": "original", "C": "regional", "D": "marginal"}, "B", "Mọi yêu cầu hoàn tiền phải kèm theo hóa đơn bản gốc.", "original (bản gốc) ≠ regional (khu vực), marginal (không đáng kể)."),
]


def build_audio_word_pick_questions(exam_id: str = "toeic_word_pick_01") -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for idx, (accent, prompt, corr_word, opts, corr_opt, trans_vi, note_vi) in enumerate(AUDIO_WORD_PICK_ITEMS, start=1):
        full_sentence = prompt.replace("______", corr_word)
        distractors = {
            k: ("ĐÚNG — Khớp hoàn toàn cả âm thanh phát âm lẫn nghĩa câu." if k == corr_opt else f"SAI — Nhiễu âm/nghĩa gần giống ('{v}'). {note_vi}")
            for k, v in opts.items()
        }
        items.append(
            {
                "id": f"{exam_id}_q{idx}",
                "exam_id": exam_id,
                "question_number": idx,
                "part": 0,
                "group_id": f"{exam_id}_g{idx}",
                "group_title": f"Audio Word-Pick #{idx}",
                "group_passage": "",
                "group_passage_vi": "",
                "prompt": prompt,
                "options": opts,
                "correct_option": corr_opt,
                "image_url": "",
                "audio_turns": [(accent, full_sentence)],
                "audio_filename": f"{exam_id}_q{idx}.mp3",
                "transcript": full_sentence,
                "transcript_vi": trans_vi,
                "speaker_accents": accent[:2],
                "grammar_topic": "Audio Word-Pick: Minimal Pairs & Homophones",
                "grammar_formula": "Nghe âm gốc + xét ngữ cảnh từ loại ngay sau chỗ trống",
                "explanation_vi": note_vi,
                "distractor_analysis": distractors,
                "key_vocab": [
                    {"word": corr_word, "ipa": "", "pos": "key", "meaning_vi": trans_vi, "example": full_sentence}
                ],
            }
        )
    return items
