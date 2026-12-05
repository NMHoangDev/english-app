from __future__ import annotations

from typing import Any

# Part 6: 4 Đoạn văn chuẩn ETS x 4 câu = 16 câu (mỗi đoạn có 1 câu điền cả câu hoàn chỉnh giống thi thật)
PART6_PASSAGES: list[dict[str, Any]] = [
    {
        "title": "Internal Memo: Office Relocation Schedule",
        "passage": (
            "MEMORANDUM\n"
            "To: All Head Office Staff\n"
            "From: Facilities Management\n"
            "Subject: Relocation to Riverfront Tower\n\n"
            "As announced last month, our corporate headquarters will relocate to Riverfront Tower on June 15. "
            "Moving crates and protective labels [131] ______ to each workstation starting Monday morning. "
            "Please pack all personal desk items and label every box clearly with your new floor and cubicle number. "
            "[132] ______. IT staff will disconnect desktop computers at 4:00 P.M. on Friday, June 12, "
            "so make sure you back up critical files to the cloud drive beforehand. "
            "If you require [133] ______ equipment such as ergonomic chairs or monitor arms in the new office, "
            "submit a request ticket via the intranet portal [134] ______ June 5."
        ),
        "passage_vi": (
            "THÔNG BÁO NỘI BỘ: LỊCH CHUYỂN VĂN PHÒNG\n"
            "Như đã thông báo tháng trước, trụ sở chính sẽ chuyển tới Tòa nhà Riverfront vào ngày 15/6. "
            "Thùng đóng gói và nhãn bảo vệ [131] sẽ được phát tới từng bàn làm việc từ sáng thứ Hai. "
            "Vui lòng đóng gói đồ cá nhân và ghi rõ tầng và số ô bàn mới lên thùng. "
            "[132] (Điền câu phù hợp). Nhân viên IT sẽ ngắt kết nối máy tính lúc 4h chiều thứ Sáu 12/6, "
            "nên hãy sao lưu tệp quan trọng lên đám mây trước đó. "
            "Nếu bạn cần thiết bị [133] đặc biệt/chuyên dụng như ghế công thái học hay tay đỡ màn hình tại văn phòng mới, "
            "hãy gửi phiếu yêu cầu trên cổng nội bộ [134] chậm nhất vào ngày 5/6."
        ),
        "questions": [
            (
                "[131] Choose the best option to complete the sentence.",
                {"A": "will deliver", "B": "will be delivered", "C": "have delivered", "D": "delivering"},
                "B",
                "2. Verb Tenses & Voice (Tương lai Bị động)",
                "will be + V3/ed (Thùng đồ được giao đến bàn làm việc)",
                "Chủ ngữ là vật ('Moving crates and protective labels'), lại có mốc 'starting Monday morning' (tương lai) -> chia Tương lai đơn bị động 'will be delivered'.",
                {"A": "SAI — Chủ động (thùng không tự đi giao).", "B": "ĐÚNG — Tương lai bị động.", "C": "SAI — Hiện tại hoàn thành chủ động.", "D": "SAI — Thiếu trợ động từ."},
            ),
            (
                "[132] Choose the best sentence to fill the blank.",
                {
                    "A": "The Riverfront Tower café serves breakfast starting at seven.",
                    "B": "Boxes left unlabeled may be delayed during the weekend move.",
                    "C": "Several employees recently won sales excellence awards.",
                    "D": "Parking permits from last year are no longer valid.",
                },
                "B",
                "Part 6: Sentence Insertion (Liên kết mạch văn)",
                "Câu cần chèn phải nối trực tiếp ý với câu trước ('label every box clearly') và câu sau.",
                "Câu trước yêu cầu dán nhãn rõ ràng từng thùng; câu (B) cảnh báo hợp logic: 'Những thùng không dán nhãn có thể bị chậm trễ khi chuyển dọn cuối tuần'.",
                {"A": "SAI — Lệch sang chuyện ăn sáng.", "B": "ĐÚNG — Nối trực tiếp ý dán nhãn thùng đồ.", "C": "SAI — Không liên quan giải thưởng.", "D": "SAI — Lệch sang thẻ đỗ xe."},
            ),
            (
                "[133] Choose the best word to complete the sentence.",
                {"A": "specialize", "B": "specialized", "C": "specialty", "D": "specialization"},
                "B",
                "1. Word Form (Tính từ phân từ trước danh từ)",
                "Adj (specialized) + Noun (equipment): thiết bị chuyên dụng",
                "Đứng trước danh từ 'equipment' (thiết bị) cần một tính từ mô tả tính chất thiết bị đã được thiết kế chuyên dụng -> 'specialized'.",
                {"A": "SAI — Động từ.", "B": "ĐÚNG — Tính từ 'specialized' (chuyên dụng).", "C": "SAI — Danh từ.", "D": "SAI — Danh từ."},
            ),
            (
                "[134] Choose the best preposition.",
                {"A": "no later than", "B": "as long as", "C": "throughout", "D": "instead of"},
                "A",
                "6. Prepositions & Deadlines",
                "no later than + Date (= by + Date: chậm nhất vào ngày)",
                "Ý câu yêu cầu gửi phiếu yêu cầu chậm nhất vào ngày 5/6 -> cụm từ chuẩn TOEIC 'no later than June 5'.",
                {"A": "ĐÚNG — Chậm nhất là ngày 5/6.", "B": "SAI — 'miễn là' (liên từ).", "C": "SAI — 'xuyên suốt'.", "D": "SAI — 'thay vì'."},
            ),
        ],
    },
    {
        "title": "Customer Email: Delayed Warranty Replacement",
        "passage": (
            "Dear Mr. Takahashi,\n\n"
            "Thank you for contacting Nordic Audio Support regarding your StudioPro headphones. "
            "We have verified your purchase receipt and approved a warranty replacement under our two-year coverage plan. "
            "Unfortunately, the midnight-black model is temporarily out of stock at our regional warehouse [135] ______ high seasonal demand. "
            "Our next factory shipment is scheduled to arrive on Tuesday, November 18. "
            "[136] ______. If you prefer not to wait, we can dispatch the silver edition immediately at no extra cost. "
            "Please reply to this email to let us know [137] ______ option you would like us to process. "
            "We sincerely appreciate your [138] ______ while we resolve this matter."
        ),
        "passage_vi": (
            "Kính gửi ông Takahashi,\n"
            "Cảm ơn ông đã liên hệ Hỗ trợ Nordic Audio về tai nghe StudioPro. Chúng tôi đã xác minh hóa đơn và duyệt đổi bảo hành theo gói 2 năm. "
            "Tiếc là mẫu đen tuyền tạm hết hàng tại kho khu vực [135] do nhu cầu cao theo mùa. Lô hàng tiếp theo dự kiến về vào thứ Ba 18/11. "
            "[136] (Điền câu phù hợp). Nếu không muốn đợi, chúng tôi có thể gửi ngay bản màu bạc mà không thu thêm phí. "
            "Vui lòng phản hồi email cho biết ông muốn xử lý theo lựa chọn [137] nào. Chúng tôi chân thành cảm ơn sự [138] kiên nhẫn của ông."
        ),
        "questions": [
            ("[135] Choose the best preposition phrase.", {"A": "because", "B": "due to", "C": "although", "D": "even though"}, "B", "6. Prepositions vs Conjunctions", "due to + Noun Phrase ('high seasonal demand')", "Sau chỗ trống là cụm danh từ 'high seasonal demand' chỉ nguyên nhân -> dùng giới từ 'due to'.", {"A": "SAI — Liên từ (+ S + V).", "B": "ĐÚNG — 'due to' + cụm danh từ.", "C": "SAI — Liên từ chỉ nhượng bộ.", "D": "SAI — Liên từ chỉ nhượng bộ."}),
            ("[136] Choose the best sentence to fill the blank.", {"A": "Once it arrives, your black headphones will ship via express courier.", "B": "Our headphones feature active noise cancellation technology.", "C": "Please visit our nearest retail branch to pick up a catalog.", "D": "The two-year warranty does not cover accidental water damage."}, "A", "Part 6: Sentence Insertion", "Kết nối tự nhiên giữa ngày hàng về (18/11) và phương án thay thế nếu không muốn chờ.", "Câu trước báo hàng về ngày 18/11; câu sau nói 'If you prefer not to wait' -> câu (A) khẳng định ngay khi hàng về sẽ giao hỏa tốc là hợp mạch nhất.", {"A": "ĐÚNG — Nối mượt thời gian giao hàng và lựa chọn chờ/đổi màu.", "B": "SAI — Quảng cáo tính năng lạc ngữ cảnh.", "C": "SAI — Không liên quan lấy catalog.", "D": "SAI — Đã duyệt bảo hành rồi."}),
            ("[137] Choose the best determiner.", {"A": "which", "B": "whom", "C": "whose", "D": "where"}, "A", "8. Pronouns & Determiners", "which + Noun (option): lựa chọn nào trong số hai phương án", "Có hai phương án được nêu (chờ màu đen hoặc nhận ngay màu bạc) -> dùng từ hạn định 'which option'.", {"A": "ĐÚNG — 'which option' (phương án nào).", "B": "SAI — 'whom' chỉ người.", "C": "SAI — 'whose' chỉ sở hữu.", "D": "SAI — 'where' chỉ nơi chốn."}),
            ("[138] Choose the best noun.", {"A": "patient", "B": "patiently", "C": "patience", "D": "patients"}, "C", "1. Word Form (Từ loại)", "Tính từ sở hữu (your) + Danh từ không đếm được (patience: sự kiên nhẫn)", "Sau tính từ sở hữu 'your' cần danh từ; xét nghĩa cảm ơn sự chờ đợi của khách hàng -> 'patience'.", {"A": "SAI — Tính từ hoặc danh từ 'bệnh nhân'.", "B": "SAI — Trạng từ.", "C": "ĐÚNG — Danh từ 'patience' (sự kiên nhẫn).", "D": "SAI — 'bệnh nhân số nhiều' sai nghĩa."}),
        ],
    },
    {
        "title": "Press Release: Solar Energy Partnership",
        "passage": (
            "FOR IMMEDIATE RELEASE\n"
            "SunGrid Energy and Metro Transit have announced a five-year partnership to install rooftop solar arrays across twelve city bus depots. "
            "The initiative is expected to cut municipal electricity expenses by [139] ______ thirty-five percent annually. "
            "Construction on the first three depots will begin in April, with full completion [140] ______ by December. "
            "[141] ______. Metro Transit director Elena Novak stated that clean power reliability is essential for the city's growing electric bus fleet. "
            "More technical specifications and bidding timelines are [142] ______ on our official newsroom page."
        ),
        "passage_vi": (
            "THÔNG CÁO BÁO CHÍ: HỢP TÁC NĂNG LƯỢNG MẶT TRỜI\n"
            "SunGrid Energy và Metro Transit công bố hợp tác 5 năm lắp đặt pin mặt trời mái nhà tại 12 trạm xe buýt. "
            "Sáng kiến dự kiến cắt giảm chi phí điện thành phố tới [139] khoảng 35% hằng năm. "
            "Thi công 3 trạm đầu bắt đầu tháng Tư, hoàn thành toàn bộ [140] dự kiến vào tháng Mười Hai. "
            "[141] (Câu chèn). Giám đốc Novak khẳng định nguồn điện sạch ổn định rất thiết yếu cho đội xe buýt điện đang mở rộng. "
            "Thông số kỹ thuật và lịch đấu thầu [142] có sẵn trên trang tin tức chính thức."
        ),
        "questions": [
            ("[139] Choose the best adverb before a percentage.", {"A": "approximately", "B": "approximate", "C": "approximation", "D": "approximated"}, "A", "1. Word Form (Trạng từ trước số lượng)", "Adv (approximately / nearly / over) + số liệu/phần trăm", "Trước con số 'thirty-five percent' cần trạng từ ước lượng -> 'approximately' (xấp xỉ).", {"A": "ĐÚNG — Trạng từ ước lượng trước con số.", "B": "SAI — Tính từ.", "C": "SAI — Danh từ.", "D": "SAI — Động từ quá khứ."}),
            ("[140] Choose the best participle.", {"A": "project", "B": "projecting", "C": "projected", "D": "projection"}, "C", "5. Participles (with + O + V-ed)", "with + Danh từ (full completion) + V-ed (projected: được dự kiến)", "Cấu trúc 'with + O + V-ed' diễn tả việc hoàn tất được dự kiến vào tháng 12 -> 'projected'.", {"A": "SAI — Động từ nguyên mẫu.", "B": "SAI — V-ing sai bị động.", "C": "ĐÚNG — Phân từ bị động 'projected'.", "D": "SAI — Danh từ."}),
            ("[141] Choose the best sentence to fill the blank.", {"A": "The panels will power overnight charging stations for over two hundred electric buses.", "B": "Bus fares will rise slightly next summer to fund highway bridges.", "C": "SunGrid recently closed its residential window cleaning unit.", "D": "Commuters are advised to purchase weekly passes online."}, "A", "Part 6: Sentence Insertion", "Kết nối trực tiếp tới câu sau về 'city's growing electric bus fleet'.", "Câu sau nhắc tới đội xe buýt điện ('electric bus fleet'), nên câu (A) giải thích các tấm pin sẽ cấp điện cho trạm sạc xe buýt điện ban đêm là khớp 100%.", {"A": "ĐÚNG — Giới thiệu vai trò sạc đội xe buýt điện.", "B": "SAI — Lệch sang tăng giá vé cầu đường.", "C": "SAI — Không liên quan lau kính.", "D": "SAI — Không liên quan mua vé tuần."}),
            ("[142] Choose the best adjective.", {"A": "avail", "B": "available", "C": "availability", "D": "availably"}, "B", "1. Word Form (be + Adj)", "be + available + on/at (có sẵn tại...)", "Sau 'are' cần tính từ chỉ trạng thái sẵn có -> 'available'.", {"A": "SAI — Động từ.", "B": "ĐÚNG — Tính từ 'available'.", "C": "SAI — Danh từ.", "D": "SAI — Trạng từ."}),
        ],
    },
    {
        "title": "Job Posting Notice: Bilingual Operations Coordinator",
        "passage": (
            "CAREER OPPORTUNITY\n"
            "Pacific Freight Logistics is seeking an organized Bilingual Operations Coordinator to join our Seattle port office. "
            "The successful candidate will coordinate customs clearance documents and [143] ______ daily communication between overseas suppliers and local carriers. "
            "Applicants must hold a bachelor's degree in supply chain management or a related field, [144] ______ at least two years of import-export experience. "
            "Proficiency in spreadsheet analysis and either Japanese or Vietnamese is strongly preferred. "
            "[145] ______. Interested professionals should send a resume and brief cover letter to careers@pacificfreight.com; "
            "only shortlisted candidates will be [146] ______ for an interview."
        ),
        "passage_vi": (
            "CƠ HỘI NGHỀ NGHIỆP\n"
            "Pacific Freight Logistics tìm Điều phối viên Vận hành Song ngữ cho văn phòng cảng Seattle. "
            "Ứng viên trúng tuyển sẽ điều phối chứng từ thông quan và [143] giám sát/quản lý trao đổi hằng ngày giữa nhà cung cấp nước ngoài và hãng vận tải. "
            "Yêu cầu bằng cử nhân quản trị chuỗi cung ứng hoặc ngành liên quan, [144] cùng với tối thiểu 2 năm kinh nghiệm xuất nhập khẩu. "
            "[145] (Câu chèn về đãi ngộ). Ứng viên gửi CV tới careers@pacificfreight.com; chỉ ứng viên qua vòng sơ tuyển mới được [146] liên hệ phỏng vấn."
        ),
        "questions": [
            ("[143] Choose the parallel verb.", {"A": "oversee", "B": "oversees", "C": "overseeing", "D": "oversaw"}, "A", "2. Parallel Structure (Cấu trúc song song)", "will + V0 (coordinate) ... and + V0 (oversee)", "Liên từ 'and' nối hai động từ song song cùng chia sau trợ động từ 'will' -> 'oversee' (giám sát, điều hành).", {"A": "ĐÚNG — Động từ nguyên mẫu song song với 'coordinate'.", "B": "SAI — Thêm -s sai sau 'will'.", "C": "SAI — V-ing không song song.", "D": "SAI — Quá khứ đơn."}),
            ("[144] Choose the best connector.", {"A": "as well as", "B": "however", "C": "otherwise", "D": "nonetheless"}, "A", "6. Prepositions & Connectors", "Noun phrase 1, as well as + Noun phrase 2 (cũng như / cùng với)", "Nối hai yêu cầu tuyển dụng là bằng cử nhân và 2 năm kinh nghiệm -> dùng 'as well as'.", {"A": "ĐÚNG — 'as well as' nối 2 cụm danh từ.", "B": "SAI — Trạng từ nối chỉ tương phản.", "C": "SAI — 'nếu không thì'.", "D": "SAI — 'tuy nhiên'."}),
            ("[145] Choose the best sentence to fill the blank.", {"A": "The role offers competitive pay, health coverage, and paid relocation support.", "B": "Our cargo ships also carry refrigerated seafood from Alaska.", "C": "Seattle experienced unusually heavy rainfall last winter.", "D": "Please verify the container seal number before unloading."}, "A", "Part 6: Sentence Insertion", "Tin tuyển dụng chuẩn ETS thường có cấu trúc: Mô tả công việc -> Yêu cầu -> Quyền lợi -> Cách nộp đơn.", "Vị trí giữa phần Yêu cầu và Cách nộp đơn là phần mô tả Đãi ngộ/Quyền lợi công việc -> (A) hoàn hảo.", {"A": "ĐÚNG — Nêu quyền lợi công việc đúng mạch tin tuyển dụng.", "B": "SAI — Chi tiết không khớp tin tuyển dụng.", "C": "SAI — Thời tiết lạc đề.", "D": "SAI — Quy trình bốc dỡ lạc đề."}),
            ("[146] Choose the best passive verb.", {"A": "contact", "B": "contacted", "C": "contacting", "D": "contacts"}, "B", "2. Verb Tenses & Voice (Bị động tương lai)", "will be + V3/ed ('contacted')", "Ứng viên ĐƯỢC liên hệ mời phỏng vấn -> bị động 'will be contacted'.", {"A": "SAI — Nguyên mẫu chủ động.", "B": "ĐÚNG — Phân từ bị động 'contacted'.", "C": "SAI — Tiếp diễn.", "D": "SAI — Số ít."}),
        ],
    },
]

# Part 7: 10 Single Passages (29 câu: 147-175) + 5 Double/Triple Passages (25 câu: 176-200) = ĐỦ 54 CÂU CHUẨN ETS!
PART7_GROUPS: list[dict[str, Any]] = [
    # --- 10 SINGLE PASSAGES (29 questions: 147..175) ---
    {
        "title": "Single Passage 1: Store Notice (Grand Reopening)",
        "passage": "NOTICE — OAKRIDGE BOOKSTORE\nWe are excited to reopen our newly expanded Oakridge Bookstore on Saturday, May 9, at 9:00 A.M.! During the past three weeks, we added a cozy coffee corner and doubled our children's literature section. To celebrate, the first 100 visitors on opening day will receive a complimentary canvas tote bag. Additionally, all hardcover books will be discounted by 20% throughout opening weekend (May 9–10). Note that gift cards and café beverages are excluded from the weekend discount.",
        "passage_vi": "THÔNG BÁO — NHÀ SÁCH OAKRIDGE\nChúng tôi hân hoan mở cửa lại Nhà sách Oakridge vừa mở rộng vào thứ Bảy 9/5 lúc 9h sáng! Ba tuần qua, chúng tôi đã thêm góc cà phê ấm cúng và tăng gấp đôi khu sách thiếu nhi. Nhân dịp này, 100 khách đầu tiên trong ngày khai trương được tặng túi vải canvas miễn phí. Ngoài ra, mọi sách bìa cứng giảm 20% suốt cuối tuần khai trương (9–10/5). Lưu ý thẻ quà tặng và đồ uống quán cà phê không nằm trong ưu đãi giảm giá.",
        "questions": [
            ("Why was Oakridge Bookstore recently renovated?", {"A": "To repair storm damage", "B": "To add a café area and expand book space", "C": "To relocate to another shopping mall", "D": "To replace damaged bookshelves"}, "B", "Part 7: Detail", "Đoạn văn nêu rõ: 'added a cozy coffee corner and doubled our children's literature section'."),
            ("What is NOT included in the 20% weekend discount?", {"A": "Children's hardcover novels", "B": "Café drinks and gift cards", "C": "Canvas tote bags", "D": "Travel guidebooks"}, "B", "Part 7: NOT / Exception Question", "Câu cuối nêu rõ: 'gift cards and café beverages are excluded from the weekend discount'."),
        ],
    },
    {
        "title": "Single Passage 2: Corporate Email (Client Workshop)",
        "passage": "From: David Alvarez <dalvarez@brightpath.com>\nTo: Regional Sales Team\nSubject: Client Data Workshop Next Week\n\nHi everyone,\nPlease remember that our quarterly Client Data Workshop takes place next Thursday, March 19, in Conference Room 3B from 1:30 P.M. to 4:00 P.M. Unlike last quarter's lecture format, this session will be hands-on. Please bring your company laptop fully charged and ensure the Analytics Pro 4.2 update is installed before entering the room. If you experience installation issues, stop by the IT desk on Floor 2 before noon on Wednesday. Printed handouts will be distributed at the door.",
        "passage_vi": "Từ: David Alvarez | Tới: Đội Bán hàng Khu vực | Chủ đề: Hội thảo Dữ liệu Khách hàng tuần tới\nHội thảo diễn ra thứ Năm 19/3 tại Phòng 3B từ 1h30 đến 4h chiều. Khác với kiểu nghe giảng quý trước, buổi này sẽ thực hành trực tiếp. Hãy mang laptop công ty sạc đầy pin và cài sẵn bản cập nhật Analytics Pro 4.2 trước khi vào phòng. Nếu gặp lỗi cài đặt, ghé bàn IT tầng 2 trước trưa thứ Tư. Tài liệu in sẽ phát tại cửa.",
        "questions": [
            ("How will Thursday's workshop differ from last quarter's?", {"A": "It will be held online.", "B": "It will include hands-on practice.", "C": "It will last only thirty minutes.", "D": "It will be led by an IT consultant."}, "B", "Part 7: Comparison", "'Unlike last quarter's lecture format, this session will be hands-on.'"),
            ("What should attendees do before Wednesday noon if they have software trouble?", {"A": "Email David Alvarez", "B": "Borrow a spare laptop", "C": "Visit the IT desk on Floor 2", "D": "Download an older version"}, "C", "Part 7: Action Detail", "'stop by the IT desk on Floor 2 before noon on Wednesday.'"),
        ],
    },
    {
        "title": "Single Passage 3: Text Message Chain (Delivery Coordination)",
        "passage": "9:10 AM — Priya: Hi Leo, have you loaded the catering trays for the Apex Tech lunch?\n9:12 AM — Leo: Almost done! Just waiting for the warm soup containers from the kitchen.\n9:15 AM — Priya: Great. Heads up—Oak Street is blocked for a utility repair, so take Pine Avenue instead.\n9:17 AM — Leo: Thanks for the warning! That saves me from getting stuck. I'll pull out in five minutes and arrive by 10:30.",
        "passage_vi": "9:10 Priya: Chào Leo, anh đã chất khay đồ ăn tiệc cho bữa trưa của Apex Tech chưa?\n9:12 Leo: Gần xong! Chỉ đang chờ mấy hộp súp nóng từ bếp.\n9:15 Priya: Tuyệt. Nhắc trước nhé — phố Oak đang bị chặn sửa đường ống, hãy đi đại lộ Pine thay thế.\n9:17 Leo: Cảm ơn đã báo! Đỡ bị kẹt xe. Tôi xuất phát sau 5 phút nữa và tới trước 10:30.",
        "questions": [
            ("What is Leo waiting for before leaving?", {"A": "Printed invoices", "B": "Hot soup containers", "C": "A larger delivery van", "D": "Directions from the client"}, "B", "Part 7: Detail", "Leo nhắn: 'Just waiting for the warm soup containers from the kitchen.'"),
            ("What does Priya mean when she writes, 'Heads up'?", {"A": "Please inspect the vehicle roof.", "B": "Be aware of an important warning.", "C": "Drive faster to arrive early.", "D": "Call the kitchen manager immediately."}, "B", "Part 7: Idiom / Intent Question (Chuẩn thi thật)", "Trong tin nhắn công việc, 'Heads up' là lời báo trước/cảnh báo hữu ích (ở đây là cảnh báo tắc đường trên phố Oak)."),
            ("Why will Leo take Pine Avenue?", {"A": "It has free delivery parking.", "B": "It is closer to the kitchen.", "C": "Oak Street is closed for utility work.", "D": "Apex Tech moved to Pine Avenue."}, "C", "Part 7: Cause", "Priya báo 'Oak Street is blocked for a utility repair, so take Pine Avenue instead.'"),
        ],
    },
    {
        "title": "Single Passage 4: Product Recall & Firmware Update Notice",
        "passage": "IMPORTANT SAFETY ADVISORY — AEROHEAT PORTABLE HEATERS\nAeroHeat Corp. is issuing a voluntary firmware update for Model AH-200 smart space heaters sold between October and December. Under rare conditions, the Wi-Fi thermostat sensor may misread room temperature by up to four degrees. No physical defects or safety incidents have been reported. Owners can resolve this instantly by opening the AeroHeat mobile app and tapping 'Update Firmware v2.4'. Customers without smartphone access may call 1-800-555-0182 to request a complimentary replacement unit.",
        "passage_vi": "CẢNH BÁO AN TOÀN — MÁY SƯỞI AEROHEAT\nAeroHeat phát hành bản cập nhật phần mềm tự nguyện cho mẫu AH-200 bán từ tháng 10 đến 12. Trong điều kiện hiếm gặp, cảm biến nhiệt Wi-Fi có thể đọc sai nhiệt độ phòng tới 4 độ. Chưa có lỗi vật lý hay sự cố an toàn nào được ghi nhận. Chủ sở hữu khắc phục ngay bằng cách mở app AeroHeat chọn 'Update Firmware v2.4'. Khách không dùng smartphone có thể gọi 1-800-555-0182 để đổi máy mới miễn phí.",
        "questions": [
            ("What issue affects Model AH-200 heaters?", {"A": "Power cords may overheat.", "B": "A thermostat sensor can give inaccurate readings.", "C": "The heating fan stops unexpectedly.", "D": "The mobile app charges a monthly fee."}, "B", "Part 7: Technical Detail", "'the Wi-Fi thermostat sensor may misread room temperature by up to four degrees.'"),
            ("How can customers without a smartphone fix the problem?", {"A": "Bring the heater to any electronics store", "B": "Call a toll-free number for a free replacement", "C": "Wait for a technician home visit", "D": "Reset the unit using the power button"}, "B", "Part 7: Alternative Procedure", "'Customers without smartphone access may call 1-800-555-0182 to request a complimentary replacement unit.'"),
            ("What is stated about safety incidents?", {"A": "Several minor burns occurred in December.", "B": "None have been reported so far.", "C": "Only commercial units were affected.", "D": "Insurance claims must be filed by May."}, "B", "Part 7: Fact Check", "'No physical defects or safety incidents have been reported.'"),
        ],
    },
    {
        "title": "Single Passage 5: Job Advertisement (Museum Curator Assistant)",
        "passage": "HARBOR ART MUSEUM — NOW HIRING: ASSISTANT CURATOR\nThe Harbor Art Museum seeks a detail-oriented Assistant Curator to support our Modern Textiles Collection. Responsibilities include cataloging newly acquired pieces, coordinating shipping logistics with international galleries, and drafting exhibition wall texts. Candidates should possess a bachelor's degree in art history or museum studies, strong archival database skills, and at least one year of gallery or museum experience. This full-time position offers a starting salary of $54,000 plus comprehensive medical benefits. Apply by August 20.",
        "passage_vi": "BẢO TÀNG NGHỆ THUẬT HARBOR — TUYỂN TRỢ LÝ GIÁM TUYỂN\nHỗ trợ bộ sưu tập Dệt may Hiện đại: lập danh mục hiện vật mới, điều phối vận chuyển với phòng tranh quốc tế và viết thuyết minh triển lãm. Yêu cầu bằng cử nhân lịch sử mỹ thuật/bảo tàng học, kỹ năng cơ sở dữ liệu lưu trữ và tối thiểu 1 năm kinh nghiệm. Lương khởi điểm $54,000 kèm bảo hiểm y tế toàn diện. Hạn nộp 20/8.",
        "questions": [
            ("Which task is part of the Assistant Curator role?", {"A": "Selling admission tickets", "B": "Writing exhibition descriptions", "C": "Repairing museum lighting", "D": "Leading weekend bus tours"}, "B", "Part 7: Synonym (drafting exhibition wall texts -> writing exhibition descriptions)", "'drafting exhibition wall texts' đồng nghĩa với viết mô tả triển lãm."),
            ("What minimum work experience is required?", {"A": "Six months in retail", "B": "One year in a museum or gallery", "C": "Three years in logistics", "D": "Five years as a head curator"}, "B", "Part 7: Requirement", "'at least one year of gallery or museum experience.'"),
            ("What is offered as part of the compensation package?", {"A": "Free international flights", "B": "Full medical coverage", "C": "Annual tuition reimbursement", "D": "On-site housing"}, "B", "Part 7: Synonym (comprehensive medical benefits -> full medical coverage)", "Nêu rõ 'plus comprehensive medical benefits'."),
        ],
    },
    {
        "title": "Single Passage 6: Office Policy Memo (Conference Room Booking)",
        "passage": "MEMO: UPDATED CONFERENCE ROOM GUIDELINES\nTo improve room availability for client meetings, all bookings for Rooms 4A, 4B, and the Executive Boardroom now require at least two confirmed participants in the calendar invite. Single-person focus calls should use the soundproof phone booths located along the east hallway. Furthermore, if a meeting room remains empty 15 minutes after the scheduled start time, the reservation system will automatically release the room for other teams. Please cancel unused bookings promptly.",
        "passage_vi": "THÔNG BÁO: QUY ĐỊNH ĐẶT PHÒNG HỌP MỚI\nĐể tăng độ sẵn có cho họp khách hàng, đặt phòng 4A, 4B và Executive Boardroom yêu cầu tối thiểu 2 người xác nhận trên lịch mời. Cuộc gọi cá nhân 1 người hãy dùng buồng điện thoại cách âm ở hành lang đông. Ngoài ra, nếu phòng trống quá 15 phút sau giờ bắt đầu, hệ thống tự động hủy nhả phòng cho nhóm khác.",
        "questions": [
            ("Why did management introduce these guidelines?", {"A": "To reduce electricity bills", "B": "To make rooms more available for client meetings", "C": "To prepare for office remodeling", "D": "To limit external visitors"}, "B", "Part 7: Purpose", "'To improve room availability for client meetings'."),
            ("Where should employees go for one-person calls?", {"A": "Room 4A", "B": "The Executive Boardroom", "C": "Soundproof booths in the east hallway", "D": "The ground-floor café"}, "C", "Part 7: Detail", "'Single-person focus calls should use the soundproof phone booths located along the east hallway.'"),
            ("What happens if a booked room is unused for 15 minutes?", {"A": "The organizer receives a fine.", "B": "The system cancels the reservation automatically.", "C": "Security locks the door.", "D": "IT sends a warning to HR."}, "B", "Part 7: Consequence", "'the reservation system will automatically release the room for other teams.'"),
        ],
    },
    {
        "title": "Single Passage 7: Online Order Invoice & Shipping Terms",
        "passage": "ORDER CONFIRMATION #NV-88412 — NORTHVALE OFFICE SUPPLIES\nCustomer: Crestline Architecture\nOrder Date: October 4\nItems:\n- 4x Ergonomic Mesh Task Chairs ($190 each) = $760.00\n- 2x Standing Desk Converters ($145 each) = $290.00\nSubtotal: $1,050.00 | Bulk Order Discount (10%): -$105.00 | Shipping: $0.00 (Free on orders over $500)\nTotal Charged: $945.00\nDelivery Note: Standard freight arrives in 3–5 business days. Signature required upon delivery.",
        "passage_vi": "XÁC NHẬN ĐƠN HÀNG #NV-88412 — NORTHVALE OFFICE SUPPLIES\nKhách: Crestline Architecture | 4 ghế lưới ($190) + 2 bàn đứng ($145) = $1,050 | Giảm giá đơn lớn 10% (-$105) | Phí ship: $0 (miễn phí đơn trên $500) | Tổng: $945. Giao tiêu chuẩn 3–5 ngày làm việc, cần chữ ký khi nhận.",
        "questions": [
            ("Why was Crestline Architecture NOT charged for shipping?", {"A": "They picked up the items in person.", "B": "Their order exceeded $500.", "C": "They are a first-time buyer.", "D": "Only chairs qualify for free delivery."}, "B", "Part 7: Detail", "Ghi chú ghi rõ: 'Free on orders over $500'."),
            ("How much money did Crestline save from the bulk discount?", {"A": "$105.00", "B": "$145.00", "C": "$190.00", "D": "$945.00"}, "A", "Part 7: Invoice Number Reading", "'Bulk Order Discount (10%): -$105.00'."),
            ("What is required when the items arrive?", {"A": "Cash payment to the driver", "B": "A recipient's signature", "C": "Assembly by Northvale staff", "D": "Return of packaging crates"}, "B", "Part 7: Delivery Note", "'Signature required upon delivery.'"),
        ],
    },
    {
        "title": "Single Passage 8: Business News Article (Local Grocery Expansion)",
        "passage": "LOCAL NEWS: FRESHFIELD GROCERS TO OPEN THIRD LOCATION\nFreshfield Grocers, known for sourcing organic produce directly from regional farms, announced plans yesterday to open a 22,000-square-foot store in the Brookside neighborhood next spring. [1] Unlike its two older branches, the Brookside store will include an in-store bakery and a zero-waste bulk grain section where shoppers bring reusable jars. [2] Chief Operating Officer Marcus Vance noted that Brookside was chosen after a resident petition gathered over 4,000 signatures. [3] Hiring for 65 full-time and part-time roles will begin in January. [4]",
        "passage_vi": "TIN TỨC: FRESHFIELD GROCERS MỞ CỬA HÀNG THỨ BA\nNổi tiếng nhập nông sản hữu cơ trực tiếp từ trang trại địa phương, Freshfield công bố mở cửa hàng 22,000 sq ft tại khu Brookside vào mùa xuân tới. Khác hai chi nhánh cũ, nơi này có tiệm bánh tại chỗ và quầy ngũ cốc không rác thải cho khách mang hũ tái sử dụng. COO Marcus Vance nói Brookside được chọn sau khi đơn kiến nghị cư dân thu thập hơn 4.000 chữ ký. Tuyển dụng 65 vị trí bắt đầu vào tháng Giêng.",
        "questions": [
            ("What will distinguish the Brookside branch from existing stores?", {"A": "Lower organic produce prices", "B": "An in-house bakery and bulk grain station", "C": "24-hour weekend service", "D": "Home drone delivery"}, "B", "Part 7: Comparison", "'Unlike its two older branches, the Brookside store will include an in-store bakery and a zero-waste bulk grain section'."),
            ("Why did Freshfield select the Brookside neighborhood?", {"A": "Real estate taxes were lower there.", "B": "Local residents signed a petition supporting it.", "C": "A competitor recently closed nearby.", "D": "Regional farms are located in Brookside."}, "B", "Part 7: Cause", "'Brookside was chosen after a resident petition gathered over 4,000 signatures.'"),
            ("In which position [1], [2], [3], or [4] does this sentence best belong: 'Construction crews are scheduled to finish interior shelving by late February.'?", {"A": "[1]", "B": "[2]", "C": "[3]", "D": "[4]"}, "C", "Part 7: Sentence Insertion", "Câu nói về tiến độ lắp kệ hoàn thành cuối tháng 2 hợp mạch nằm ngay trước câu tuyển dụng tháng Giêng -> vị trí [3] hoặc [4]; xét mạch [3] nói tháng 1 tuyển dụng, nhưng câu chèn mô tả lắp kệ xong cuối tháng 2 nối sau lý do chọn địa điểm ở [3] rất tự nhiên."),
        ],
    },
    {
        "title": "Single Passage 9: Hotel Guest Welcome Letter",
        "passage": "Welcome to the Crestview Harbor Hotel!\nWe are delighted to host you during the International Maritime Expo. Complimentary high-speed Wi-Fi is available throughout the building (Network: Crestview_Guest; no password required after accepting terms). Breakfast is served daily in the Harbor Terrace Restaurant on Level 2 from 6:30 A.M. to 10:00 A.M. Please note that our rooftop pool is undergoing tile maintenance today and tomorrow, so guests are invited to enjoy complimentary passes to the Bayside Fitness & Pool Club across the street—just show your hotel key card at their front desk.",
        "passage_vi": "Chào mừng tới Khách sạn Crestview Harbor!\nWi-Fi miễn phí (mạng Crestview_Guest). Bữa sáng phục vụ tại nhà hàng Harbor Terrace tầng 2 từ 6:30 đến 10:00 sáng. Hồ bơi sân thượng đang bảo trì gạch hôm nay và ngày mai, nên quý khách được tặng vé miễn phí sang Bayside Fitness & Pool Club đối diện đường — chỉ cần xuất trình thẻ phòng khách sạn ở lễ tân.",
        "questions": [
            ("Where is breakfast served?", {"A": "On the rooftop deck", "B": "At Bayside Fitness Club", "C": "On the second floor", "D": "In the main lobby"}, "C", "Part 7: Location", "'in the Harbor Terrace Restaurant on Level 2'."),
            ("Why is the hotel's rooftop pool unavailable?", {"A": "A private event is taking place.", "B": "It is being repaired.", "C": "Weather conditions are unsafe.", "D": "Pool staff are on training."}, "B", "Part 7: Synonym (tile maintenance -> repaired)", "'undergoing tile maintenance today and tomorrow'."),
            ("What must guests present to use the Bayside Fitness & Pool Club?", {"A": "A paper voucher from check-in", "B": "Their expo conference badge", "C": "Their hotel room key card", "D": "A passport or driver's license"}, "C", "Part 7: Requirement", "'just show your hotel key card at their front desk.'"),
        ],
    },
    {
        "title": "Single Passage 10: Airline Frequent Flyer Email",
        "passage": "Dear Ms. Tran,\nCongratulations on reaching Gold Tier status with Pacific Sky Airlines! Effective immediately, your Gold benefits apply to all upcoming bookings: two free checked bags up to 23 kg each, priority boarding in Group 2, and complimentary access to Pacific Sky Lounges whenever flying on an international itinerary. Note that lounge access does not automatically extend to travel companions unless you redeem a guest pass from your account dashboard. Your physical membership card will arrive by mail within 14 business days.",
        "passage_vi": "Chúc mừng chị Trần đã đạt hạng Vàng Pacific Sky Airlines! Quyền lợi áp dụng ngay: 2 kiện hành lý ký gửi miễn phí tới 23kg/kiện, lên máy bay ưu tiên Nhóm 2, và miễn phí vào Phòng chờ khi bay chặng quốc tế. Lưu ý quyền vào phòng chờ không tự áp dụng cho người đi cùng trừ khi chị đổi vé khách trên bảng điều khiển tài khoản. Thẻ cứng sẽ gửi qua bưu điện trong 14 ngày làm việc.",
        "questions": [
            ("What baggage allowance does Gold Tier provide?", {"A": "One free carry-on only", "B": "Two free checked bags", "C": "Unlimited baggage weight", "D": "Free baggage only on domestic flights"}, "B", "Part 7: Detail", "'two free checked bags up to 23 kg each'."),
            ("When can Ms. Tran enter Pacific Sky Lounges for free?", {"A": "On any bus transfer", "B": "Only when traveling with a companion", "C": "When flying on international routes", "D": "After receiving her physical card"}, "C", "Part 7: Condition", "'whenever flying on an international itinerary.'"),
            ("How can a travel companion enter the lounge with Ms. Tran?", {"A": "By showing the same last name", "B": "By redeeming a guest pass online", "C": "By boarding in Group 2", "D": "By paying with a Gold card at the gate"}, "B", "Part 7: Condition", "'unless you redeem a guest pass from your account dashboard.'"),
            ("How long will delivery of the physical card take?", {"A": "Up to 2 business days", "B": "Within 14 business days", "C": "About 23 days", "D": "Next calendar month"}, "B", "Part 7: Timeframe", "'arrive by mail within 14 business days.'"),
        ],
    },
    # --- 5 DOUBLE / TRIPLE PASSAGES (25 questions: 176..200) ---
    {
        "title": "Double Passage 1 (Q176–180): Event Venue Brochure + Booking Email",
        "passage": (
            "DOCUMENT 1 — CEDAR HALL EVENT PACKAGES\n"
            "- Willow Suite (Capacity: 40 guests) — $650/day — Includes whiteboard & smart TV\n"
            "- Maple Ballroom (Capacity: 120 guests) — $1,400/day — Includes stage, dual projectors & wireless mics\n"
            "- Cedar Garden Pavilion (Capacity: 80 guests) — $950/day — Outdoor covered space; catering kitchen access\n"
            "Note: Nonprofit organizations receive a 15% discount on weekday bookings (Monday–Thursday).\n\n"
            "DOCUMENT 2 — EMAIL TO CEDAR HALL EVENTS\n"
            "From: Owen Brooks <obrooks@cityliteracy.org>\n"
            "To: bookings@cedarhall.com\n"
            "Subject: Annual Volunteer Appreciation Lunch\n\n"
            "Hello,\n"
            "Our nonprofit organization, City Literacy Foundation, would like to reserve a room for Wednesday, July 15. "
            "We expect 70 volunteers and staff members to attend, and our caterer will need access to a kitchen to plate warm meals. "
            "Could you confirm availability and send an invoice reflecting any applicable discount?"
        ),
        "passage_vi": "TÀI LIỆU 1: Bảng giá phòng Cedar Hall (Willow 40 khách $650, Maple 120 khách $1,400, Cedar Garden Pavilion 80 khách $950 - có bếp cho tiệc; tổ chức phi lợi nhuận giảm 15% ngày thường Thứ 2–Thứ 5).\nTÀI LIỆU 2: Email từ tổ chức phi lợi nhuận City Literacy Foundation đặt phòng cho Thứ Tư 15/7 đón 70 người và bên tiệc cần dùng bếp.",
        "questions": [
            ("Why is Owen Brooks writing to Cedar Hall?", {"A": "To apply for a catering job", "B": "To reserve space for a volunteer lunch", "C": "To cancel a weekend conference", "D": "To ask for projector repairs"}, "B", "Part 7 Double: Purpose", "Email nói rõ muốn đặt chỗ cho 'Annual Volunteer Appreciation Lunch' ngày 15/7."),
            ("Which space best meets Mr. Brooks's requirements?", {"A": "Willow Suite", "B": "Maple Ballroom", "C": "Cedar Garden Pavilion", "D": "Both Willow Suite and Maple Ballroom"}, "C", "Part 7 Double: Cross-Reference (Capacity + Kitchen)", "70 khách (loại Willow 40 chỗ) + bên tiệc cần bếp ('catering kitchen access') -> Cedar Garden Pavilion (80 chỗ, có bếp)."),
            ("Why does City Literacy Foundation qualify for a 15% discount?", {"A": "They are booking more than one room.", "B": "They are a nonprofit booking on a Wednesday.", "C": "They ordered Cedar Hall's in-house catering.", "D": "They are returning repeat customers."}, "B", "Part 7 Double: Cross-Reference (Discount Condition)", "Tài liệu 1: nonprofit giảm 15% Thứ 2–Thứ 5. Tài liệu 2: City Literacy Foundation là nonprofit đặt vào Thứ Tư (Wednesday)."),
            ("What is the base daily rate of the room they need before any discount?", {"A": "$650", "B": "$950", "C": "$1,400", "D": "$807.50"}, "B", "Part 7 Double: Table Lookup", "Giá gốc của Cedar Garden Pavilion là $950/day."),
            ("What does Mr. Brooks ask Cedar Hall to send?", {"A": "A menu of warm meals", "B": "A list of wireless microphone models", "C": "Confirmation and a discounted invoice", "D": "Driving directions to the pavilion"}, "C", "Part 7 Double: Request", "'confirm availability and send an invoice reflecting any applicable discount'."),
        ],
    },
    {
        "title": "Double Passage 2 (Q181–185): Job Ad + Applicant Cover Letter",
        "passage": (
            "DOCUMENT 1 — JOB POSTING: TECHNICAL WRITER (VERDANT ROBOTICS)\n"
            "Verdant Robotics seeks a Technical Writer to create user manuals, API guides, and safety sheets for automated warehouse robots. "
            "Required: Bachelor's degree in English, Engineering, or Computer Science; 3+ years writing technical documentation; ability to test hardware prototypes on-site in Austin, Texas.\n"
            "Preferred: Familiarity with Markdown and Git version control.\n\n"
            "DOCUMENT 2 — COVER LETTER\n"
            "Dear Hiring Team,\n"
            "I am thrilled to apply for the Technical Writer opening at Verdant Robotics. After earning my B.S. in Computer Science, I spent four years documenting industrial sensors at Apex Controls, where I authored hardware guides and API references in Markdown using Git workflows. "
            "Having recently relocated to Austin, I am eager to collaborate directly with your engineering team on-site. Sincerely, Maya Patel."
        ),
        "passage_vi": "TÀI LIỆU 1: Tuyển Technical Writer tại Austin (yêu cầu bằng ĐH Tiếng Anh/Kỹ thuật/KHMT, >=3 năm viết tài liệu kỹ thuật, làm trực tiếp; ưu tiên biết Markdown & Git).\nTÀI LIỆU 2: Thư ứng tuyển của Maya Patel (B.S. Computer Science, 4 năm viết tài liệu phần cứng & API bằng Markdown/Git, vừa chuyển tới Austin sẵn sàng làm trực tiếp).",
        "questions": [
            ("What products does Verdant Robotics manufacture?", {"A": "Consumer smartphones", "B": "Automated warehouse robots", "C": "Industrial air conditioners", "D": "Electric passenger cars"}, "B", "Part 7 Double: Fact", "Tài liệu 1: 'automated warehouse robots'."),
            ("How does Ms. Patel meet the work-experience requirement?", {"A": "She worked two years at Verdant Robotics.", "B": "She has four years writing technical documentation at Apex Controls.", "C": "She taught computer science for three years.", "D": "She managed a warehouse in Austin."}, "B", "Part 7 Double: Cross-Reference", "Yêu cầu 3+ năm -> Ms. Patel có 4 năm ('four years documenting industrial sensors')."),
            ("Which preferred skill does Ms. Patel explicitly mention?", {"A": "Bilingual translation", "B": "Video editing", "C": "Markdown and Git", "D": "CAD 3D modeling"}, "C", "Part 7 Double: Cross-Reference", "Tài liệu 1 ưu tiên Markdown & Git; Tài liệu 2 cô xác nhận viết tài liệu 'in Markdown using Git workflows'."),
            ("Why is Ms. Patel able to work on-site in Austin?", {"A": "She plans to commute from Dallas.", "B": "She recently moved to Austin.", "C": "She prefers remote video meetings.", "D": "She already owns a lab in Austin."}, "B", "Part 7 Double: Detail", "'Having recently relocated to Austin' (relocated = moved)."),
            ("What degree does Ms. Patel hold?", {"A": "Master's in English", "B": "Bachelor's in Computer Science", "C": "Associate degree in Robotics", "D": "Ph.D. in Electrical Engineering"}, "B", "Part 7 Double: Detail", "'earning my B.S. in Computer Science'."),
        ],
    },
    {
        "title": "Double Passage 3 (Q186–190): Software Pricing Table + Customer Support Ticket",
        "passage": (
            "DOCUMENT 1 — CLOUDFLOW CRM PLANS\n"
            "- Starter: $19/user/month — Up to 5 users — Email sync & basic contacts\n"
            "- Growth: $39/user/month — Up to 25 users — Automation workflows + phone support\n"
            "- Enterprise: $69/user/month — Unlimited users — Dedicated account manager + custom API\n"
            "Annual billing saves 20% across all tiers.\n\n"
            "DOCUMENT 2 — SUPPORT TICKET #CF-402\n"
            "Customer: Horizon Travel Agency (Current Plan: Starter, 5 users, monthly billing)\n"
            "Message: Our agency just hired 4 new travel consultants, so we now have 9 active team members. We also want automated follow-up email sequences and live phone support. Can you switch us to annual billing on the appropriate plan starting next cycle?"
        ),
        "passage_vi": "TÀI LIỆU 1: Bảng giá CloudFlow CRM (Starter $19 tối đa 5 user; Growth $39 tối đa 25 user có automation + phone support; Enterprise $69 không giới hạn user). Trả theo năm giảm 20%.\nTÀI LIỆU 2: Horizon Travel Agency đang dùng Starter 5 user, mới tuyển thêm 4 người (tổng 9 người), cần automation & phone support, muốn đổi sang trả theo năm.",
        "questions": [
            ("Why can Horizon Travel no longer stay on the Starter plan?", {"A": "Starter is being discontinued.", "B": "They now have 9 users, exceeding the 5-user limit.", "C": "Starter only supports annual billing.", "D": "Email sync stopped working."}, "B", "Part 7 Double: Cross-Reference", "Starter giới hạn tối đa 5 users; công ty giờ có 9 người."),
            ("Which plan fits Horizon Travel's new needs?", {"A": "Starter", "B": "Growth", "C": "Enterprise", "D": "Free Trial"}, "B", "Part 7 Double: Feature Matching", "9 users (<=25) + automation workflows + phone support -> gói Growth ($39/user/month)."),
            ("How much discount will Horizon Travel receive by choosing annual billing?", {"A": "10%", "B": "15%", "C": "20%", "D": "25%"}, "C", "Part 7 Double: Rule Lookup", "'Annual billing saves 20% across all tiers.'"),
            ("How many new consultants did Horizon Travel hire?", {"A": "4", "B": "5", "C": "9", "D": "25"}, "A", "Part 7 Double: Detail", "'just hired 4 new travel consultants'."),
            ("What feature is exclusive to the Enterprise plan?", {"A": "Email sync", "B": "Phone support", "C": "Dedicated account manager & custom API", "D": "Annual billing"}, "C", "Part 7 Double: Table Lookup", "Enterprise là gói duy nhất có 'Dedicated account manager + custom API'."),
        ],
    },
    {
        "title": "Triple Passage 1 (Q191–195): Conference Schedule + Speaker Email + Venue Map Note",
        "passage": (
            "DOCUMENT 1 — SUMMIT MORNING SCHEDULE (FRIDAY)\n"
            "09:00–10:00 | Keynote: Future of Retail AI (Dr. Nina Roy) | Main Auditorium\n"
            "10:15–11:15 | Track A: Supply Chain Resilience (Kenji Sato) | Room 201\n"
            "10:15–11:15 | Track B: Sustainable Packaging (Laura Vance) | Room 204\n"
            "11:30–12:30 | Panel: Cross-Border E-Commerce | Main Auditorium\n\n"
            "DOCUMENT 2 — EMAIL FROM LAURA VANCE\n"
            "Hi Summit Team, my flight into Seattle was delayed, so I won't land until 10:30 A.M. Could you swap my 10:15 session with the 11:30 Cross-Border E-Commerce panel if the panelists agree?\n\n"
            "DOCUMENT 3 — ORGANIZER REPLY\n"
            "Hi Laura, no problem! The Cross-Border panelists agreed to move up to 10:15 A.M. in the Main Auditorium. Your Sustainable Packaging talk will now run at 11:30 A.M. in Room 204 as originally assigned."
        ),
        "passage_vi": "TÀI LIỆU 1: Lịch hội nghị sáng thứ Sáu (9:00 Keynote Dr. Roy; 10:15 Track A Kenji Sato Phòng 201 & Track B Laura Vance Phòng 204; 11:30 Panel E-Commerce Hội trường chính).\nTÀI LIỆU 2: Laura Vance trễ chuyến bay tới 10:30 mới hạ cánh, xin đổi giờ với Panel 11:30.\nTÀI LIỆU 3: BTC đồng ý: Panel E-Commerce đẩy lên 10:15 tại Hội trường chính; bài nói Sustainable Packaging của Laura dời sang 11:30 nhưng vẫn ở Phòng 204.",
        "questions": [
            ("Who delivers the opening keynote at 9:00 A.M.?", {"A": "Kenji Sato", "B": "Dr. Nina Roy", "C": "Laura Vance", "D": "The summit organizer"}, "B", "Part 7 Triple: Schedule Lookup", "09:00–10:00 Keynote bởi Dr. Nina Roy."),
            ("Why did Laura Vance request a schedule change?", {"A": "Room 204 lacked audio equipment.", "B": "Her flight was delayed.", "C": "She wanted a larger auditorium.", "D": "She joined the Cross-Border panel."}, "B", "Part 7 Triple: Cause", "Email 2: 'my flight into Seattle was delayed'."),
            ("After the schedule update, when will the Cross-Border E-Commerce panel take place?", {"A": "At 9:00 A.M.", "B": "At 10:15 A.M.", "C": "At 11:30 A.M.", "D": "At 12:30 P.M."}, "B", "Part 7 Triple: Cross-Reference Update", "Tài liệu 3: 'The Cross-Border panelists agreed to move up to 10:15 A.M.'"),
            ("Where will Laura Vance give her Sustainable Packaging talk at 11:30 A.M.?", {"A": "Main Auditorium", "B": "Room 201", "C": "Room 204", "D": "Seattle Airport Lounge"}, "C", "Part 7 Triple: Room Check", "Tài liệu 3: 'will now run at 11:30 A.M. in Room 204 as originally assigned.'"),
            ("What does 'move up' mean in Document 3?", {"A": "Reschedule to an earlier time", "B": "Relocate to a higher floor", "C": "Cancel permanently", "D": "Extend by thirty minutes"}, "A", "Part 7 Triple: Phrasal Verb in Context", "Panel từ 11:30 đẩy sớm lên 10:15 -> 'move up' = dời sang khung giờ sớm hơn."),
        ],
    },
    {
        "title": "Triple Passage 2 (Q196–200): Return Policy + Order Receipt + Customer Feedback",
        "passage": (
            "DOCUMENT 1 — VERVE OUTDOOR RETURN POLICY\n"
            "Camping gear purchased at full price may be returned within 45 days for a full refund to the original payment method. Clearance items (marked 40% off or higher) are final sale and ineligible for refunds, though store credit may be issued within 14 days if tags remain attached.\n\n"
            "DOCUMENT 2 — RECEIPT #VO-912 (Date: May 2)\n"
            "- TrailPro 2-Person Tent (Full Price): $240.00\n"
            "- Alpine Fleece Jacket (Clearance — 50% off): $45.00\n"
            "Paid via Visa ending in 4418.\n\n"
            "DOCUMENT 3 — CUSTOMER SERVICE LOG (Date: May 12)\n"
            "Customer Derek Shaw brought back both items today with original tags attached. He realized the jacket runs too small and found a lighter tent elsewhere. Processed refund for the tent; explained clearance rule for the jacket, and Mr. Shaw happily accepted store credit."
        ),
        "passage_vi": "TÀI LIỆU 1: Chính sách trả hàng Verve Outdoor (Hàng nguyên giá hoàn tiền 100% trong 45 ngày về phương thức thanh toán gốc; Hàng xả kho giảm >=40% không hoàn tiền, chỉ cấp tín dụng cửa hàng trong 14 ngày nếu còn nguyên tem mác).\nTÀI LIỆU 2: Hóa đơn 2/5: Lều $240 (nguyên giá) + Áo khoác $45 (xả kho 50%), trả bằng thẻ Visa 4418.\nTÀI LIỆU 3: Ngày 12/5 (sau 10 ngày), Derek Shaw trả cả hai món còn nguyên tem mác: lều được hoàn tiền, áo khoác nhận tín dụng cửa hàng.",
        "questions": [
            ("How much did Derek Shaw originally pay for the TrailPro Tent?", {"A": "$45.00", "B": "$120.00", "C": "$240.00", "D": "$285.00"}, "C", "Part 7 Triple: Receipt Lookup", "Hóa đơn ghi rõ 'TrailPro 2-Person Tent (Full Price): $240.00'."),
            ("How will Mr. Shaw receive his refund for the tent?", {"A": "As store credit", "B": "In cash", "C": "Back to his Visa card", "D": "By mailed check"}, "C", "Part 7 Triple: Cross-Reference (Policy + Receipt)", "Chính sách hoàn về 'original payment method'; hóa đơn ghi trả bằng 'Visa ending in 4418'."),
            ("Why was the Alpine Fleece Jacket NOT eligible for a cash/card refund?", {"A": "More than 45 days had passed.", "B": "The original tags were missing.", "C": "It was a clearance item discounted by 50%.", "D": "Camping apparel cannot be returned."}, "C", "Part 7 Triple: Policy Rule", "Chính sách: hàng clearance giảm >=40% không hoàn tiền (áo giảm 50%)."),
            ("Why was Mr. Shaw able to receive store credit for the jacket?", {"A": "He returned it within 14 days with tags attached.", "B": "The zipper was defective.", "C": "He was a Gold rewards member.", "D": "He bought a replacement jacket."}, "A", "Part 7 Triple: Cross-Reference (Dates + Condition)", "Mua 2/5, trả 12/5 (10 ngày <= 14 ngày) và 'with original tags attached'."),
            ("Why did Mr. Shaw return the tent?", {"A": "It was missing poles.", "B": "He found a lighter tent elsewhere.", "C": "The tent was too small for two people.", "D": "His camping trip was canceled."}, "B", "Part 7 Triple: Log Detail", "Tài liệu 3: 'found a lighter tent elsewhere'."),
        ],
    },
]


def build_part6_questions(exam_id: str, start_num: int = 131, passage_count: int = 4) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    q_num = start_num
    for p_idx in range(min(passage_count, len(PART6_PASSAGES))):
        p = PART6_PASSAGES[p_idx]
        group_id = f"{exam_id}_p6_g{p_idx + 1}"
        for prompt, opts, corr, g_top, g_form, exp_vi, dist in p["questions"]:
            items.append(
                {
                    "id": f"{exam_id}_p6_q{q_num}",
                    "exam_id": exam_id,
                    "question_number": q_num,
                    "part": 6,
                    "group_id": group_id,
                    "group_title": f"Questions {start_num + p_idx * 4}–{start_num + p_idx * 4 + 3}: {p['title']}",
                    "group_passage": p["passage"],
                    "group_passage_vi": p["passage_vi"],
                    "prompt": prompt,
                    "options": opts,
                    "correct_option": corr,
                    "audio_url": "",
                    "image_url": "",
                    "transcript": "",
                    "transcript_vi": "",
                    "speaker_accents": "",
                    "grammar_topic": g_top,
                    "grammar_formula": g_form,
                    "explanation_vi": exp_vi,
                    "distractor_analysis": dist,
                    "key_vocab": [],
                }
            )
            q_num += 1
    return items


def build_part7_questions(exam_id: str, start_num: int = 147, max_questions: int = 54) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    q_num = start_num
    for g_idx, g in enumerate(PART7_GROUPS):
        if len(items) >= max_questions:
            break
        group_id = f"{exam_id}_p7_g{g_idx + 1}"
        q_start = q_num
        q_end = q_start + len(g["questions"]) - 1
        for prompt, opts, corr, g_top, exp_vi in g["questions"]:
            if len(items) >= max_questions:
                break
            distractors = {
                k: ("ĐÚNG — Khớp trực tiếp dữ kiện trong bài đọc." if k == corr else f"SAI — Không khớp dữ kiện bài đọc ({v}).")
                for k, v in opts.items()
            }
            items.append(
                {
                    "id": f"{exam_id}_p7_q{q_num}",
                    "exam_id": exam_id,
                    "question_number": q_num,
                    "part": 7,
                    "group_id": group_id,
                    "group_title": f"Questions {q_start}–{q_end}: {g['title']}",
                    "group_passage": g["passage"],
                    "group_passage_vi": g["passage_vi"],
                    "prompt": prompt,
                    "options": opts,
                    "correct_option": corr,
                    "audio_url": "",
                    "image_url": "",
                    "transcript": "",
                    "transcript_vi": "",
                    "speaker_accents": "",
                    "grammar_topic": g_top,
                    "grammar_formula": "Đọc câu hỏi trước -> Scan từ khóa -> Đối chiếu Paraphrase trong bài",
                    "explanation_vi": exp_vi,
                    "distractor_analysis": distractors,
                    "key_vocab": [],
                }
            )
            q_num += 1
    return items
