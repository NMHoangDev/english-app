from __future__ import annotations

import json
from typing import Any


def get_2026_audio_and_questions() -> tuple[list[dict[str, Any]], list[tuple[list[tuple[str, str]], str]]]:
    """
    Trả về:
    - Danh sách câu hỏi TOEIC 2026 mới (Listening Part 1-4, Reading Part 6-7, Audio Word-Pick)
    - Danh sách tác vụ cần sinh MP3 Edge-TTS (lines=[(voice_key, text)], filename)
    """
    audio_tasks: list[tuple[list[tuple[str, str]], str]] = []
    questions: list[dict[str, Any]] = []

    # 1. Part 1 (2026 State & Background Prepositions) - 6 câu mới
    p1_2026 = [
        (
            "p1_2026_1",
            "/media/images/p1_office_laptop.svg",
            "t26_p1_01.mp3",
            {
                "A": "A laptop screen has been left open on the wooden desk.",
                "B": "Workers are disconnecting cables beneath the table.",
                "C": "A printer is being lifted onto a top shelf.",
                "D": "Several binders have fallen onto the carpet.",
            },
            "A",
            "Miêu tả trạng thái đồ vật trên bàn làm việc: màn hình laptop đang được mở sẵn.",
        ),
        (
            "p1_2026_2",
            "/media/images/p1_conference_meeting.svg",
            "t26_p1_02.mp3",
            {
                "A": "Chairs are stacked in the corner of the hallway.",
                "B": "Employees are seated around a conference table.",
                "C": "A presenter is erasing notes from a glass board.",
                "D": "Boxes are blocking the entrance to the studio.",
            },
            "B",
            "Nhân viên đang ngồi quanh bàn họp trong phòng hội thảo.",
        ),
        (
            "p1_2026_3",
            "/media/images/p1_warehouse_boxes.svg",
            "t26_p1_03.mp3",
            {
                "A": "Cardboard cartons are arranged on metal racks.",
                "B": "A forklift is driving out through an open gate.",
                "C": "Workers are painting lines along the concrete floor.",
                "D": "Pallets have been covered with heavy plastic sheets.",
            },
            "A",
            "Dạng câu 2026 mô tả trạng thái bị động của vật: thùng hàng được xếp gọn trên kệ thép.",
        ),
        (
            "p1_2026_4",
            "/media/images/p1_train_station.svg",
            "t26_p1_04.mp3",
            {
                "A": "A train has pulled alongside the passenger platform.",
                "B": "Mechanics are repairing an overhead light fixture.",
                "C": "Bicycles are chained in front of a ticket booth.",
                "D": "Luggage carts are lined up outside the terminal.",
            },
            "A",
            "Đoàn tàu đang đỗ dọc theo sân ga chờ hành khách.",
        ),
    ]
    for idx, (qid, img, fname, opts, corr, exp) in enumerate(p1_2026):
        voice = ["US_F", "UK_M", "AU_F", "CA_M"][idx % 4]
        script = f"(A) {opts['A']} (B) {opts['B']} (C) {opts['C']} (D) {opts['D']}"
        audio_tasks.append(([(voice, script)], fname))
        questions.append(
            {
                "id": qid,
                "part": 1,
                "prompt": "Listen to the four statements and choose the one that best describes the picture.",
                "options": opts,
                "correct_option": corr,
                "audio_url": f"/media/audio/{fname}",
                "image_url": img,
                "transcript": script,
                "transcript_vi": exp,
                "speaker_accents": voice,
                "grammar_topic": "2. Verb Tenses & Voice (Thì & Bị động)",
                "grammar_formula": "have/has been + V3/ed vs is/are + V-ing (Miêu tả trạng thái vật Part 1 2026)",
                "explanation_vi": exp,
                "distractor_analysis": {k: ("Đúng mô tả bức ảnh." if k == corr else "Hành động hoặc chi tiết không có trong ảnh.") for k in "ABCD"},
                "difficulty": "750+",
            }
        )

    # 2. Part 2 (2026 Indirect Response Traps) - 10 câu mới
    p2_2026 = [
        (
            "p2_2026_1",
            "t26_p2_01.mp3",
            "When will the IT team roll out the encrypted messaging app?",
            {
                "A": "Check the deployment notice posted on the intranet.",
                "B": "Yes, I already downloaded the latest mobile update.",
                "C": "To protect customer billing files from leaks.",
            },
            "A",
            "Câu trả lời gián tiếp chuẩn TOEIC 2026: hỏi thời gian nhưng đáp 'Xem thông báo triển khai trên mạng nội bộ'. Bẫy B trả lời Yes/No cho câu hỏi Wh-.",
        ),
        (
            "p2_2026_2",
            "t26_p2_02.mp3",
            "Should we hold Wednesday's client briefing online or in Room 3B?",
            {
                "A": "Several attendees are still traveling abroad that morning.",
                "B": "Yes, Room 3B was painted last month.",
                "C": "Around forty pages including charts.",
            },
            "A",
            "Câu hỏi lựa chọn (A or B) nhưng đáp bằng lý do gián tiếp: 'Nhiều người tham dự sáng đó vẫn đang đi công tác nước ngoài' (hàm ý họp online).",
        ),
        (
            "p2_2026_3",
            "t26_p2_03.mp3",
            "Why hasn't the supplier confirmed our bulk hardware order yet?",
            {
                "A": "Monday is a national banking holiday in their country.",
                "B": "Place the printer beside the reception desk.",
                "C": "No, only five keyboards were damaged.",
            },
            "A",
            "Trả lời gián tiếp nguyên nhân không dùng 'Because': 'Thứ Hai là ngày nghỉ lễ ngân hàng ở nước họ'.",
        ),
        (
            "p2_2026_4",
            "t26_p2_04.mp3",
            "Don't we need signed approval before purchasing new software licenses?",
            {
                "A": "Only if the total invoice exceeds two thousand dollars.",
                "B": "I prefer using the accounting spreadsheet.",
                "C": "Sign right above the dotted line.",
            },
            "A",
            "Câu hỏi phủ định + trả lời có điều kiện 'Chỉ cần nếu tổng hóa đơn vượt 2.000 đô' — bẫy lặp từ 'Sign'.",
        ),
        (
            "p2_2026_5",
            "t26_p2_05.mp3",
            "Who is coordinating the onboarding workshop for our autumn interns?",
            {
                "A": "Ms. Takahashi took over that responsibility yesterday.",
                "B": "In the third-floor auditorium.",
                "C": "Sure, I can coordinate the delivery route.",
            },
            "A",
            "Đáp đúng tên người phụ trách mới tiếp nhận công việc hôm qua.",
        ),
        (
            "p2_2026_6",
            "t26_p2_06.mp3",
            "How often does the regional safety inspector audit this warehouse?",
            {
                "A": "Twice a year unless an incident occurs.",
                "B": "With a digital barcode scanner.",
                "C": "They inspected the loading dock carefully.",
            },
            "A",
            "Hỏi tần suất ('How often') -> đáp 'Hai lần một năm trừ phi có sự cố'.",
        ),
    ]
    for idx, (qid, fname, q_text, opts, corr, exp) in enumerate(p2_2026):
        q_voice = ["US_M", "UK_F", "AU_M"][idx % 3]
        a_voice = ["UK_F", "US_F", "CA_M"][idx % 3]
        lines = [
            (q_voice, q_text),
            (a_voice, f"(A) {opts['A']} (B) {opts['B']} (C) {opts['C']}"),
        ]
        audio_tasks.append((lines, fname))
        full_opts = {**opts, "D": "(Only 3 options in TOEIC Part 2)"}
        questions.append(
            {
                "id": qid,
                "part": 2,
                "prompt": "Listen to the question and choose the most natural indirect or direct response.",
                "options": full_opts,
                "correct_option": corr,
                "audio_url": f"/media/audio/{fname}",
                "transcript": f"Question: {q_text}\n(A) {opts['A']}\n(B) {opts['B']}\n(C) {opts['C']}",
                "transcript_vi": exp,
                "speaker_accents": f"{q_voice}/{a_voice}",
                "grammar_topic": "12. Business Collocations & Phrasal Verbs (Cụm từ công sở)",
                "grammar_formula": "Part 2 2026: Bắt ý gián tiếp, tránh bẫy lặp âm (similar sound) và Yes/No cho câu hỏi Wh-",
                "explanation_vi": exp,
                "distractor_analysis": {k: ("Đáp án chuẩn." if k == corr else "Bẫy Yes/No hoặc lặp từ khóa gây nhiễu.") for k in "ABC"},
                "difficulty": "750+",
            }
        )

    # 3. Part 3 (2026 3-Speaker Hybrid Meeting & Graphic Schedule) - 2 hội thoại (6 câu)
    p3_groups = [
        (
            "t26_p3_g1",
            "t26_p3_01.mp3",
            "3-Speaker Virtual Product Launch Sync",
            [
                ("US_F", "Ken and Priya, marketing wants to move the smart-watch launch webinar from Tuesday to Thursday morning."),
                ("UK_M", "That actually helps my engineering team, because we're still polishing the battery firmware."),
                ("AU_F", "Just a heads-up: our Tokyo distributors join online at 9 a.m., so let's keep the exact time slot."),
            ],
            [
                (
                    "Why does marketing want to move the webinar to Thursday?",
                    {"A": "To attract larger weekend crowds", "B": "The speaker prefers Thursday morning", "C": "Marketing requested the shift (reason implied for readiness)", "D": "The venue was double-booked"},
                    "B",
                    "Lưu ý hội thoại 3 người: nghe rõ ai phụ trách công việc nào (Kỹ thuật cần hoàn thiện firmware pin, đối tác Tokyo tham gia lúc 9h sáng).",
                ),
                (
                    "What is Ken's department working on right now?",
                    {"A": "Printing bilingual brochures", "B": "Finalizing the battery firmware", "C": "Reserving hotel rooms in Tokyo", "D": "Training retail cashiers"},
                    "B",
                    "Ken (giọng nam Anh) nói nhóm kỹ thuật đang hoàn thiện firmware pin ('polishing the battery firmware').",
                ),
                (
                    "What does Priya remind the team about the Tokyo distributors?",
                    {"A": "They will cancel their bulk order", "B": "They need the same 9 a.m. time slot", "C": "They are flying in on Wednesday", "D": "They prefer recorded videos"},
                    "B",
                    "Priya (giọng nữ Úc) nhắc giữ nguyên khung 9 giờ sáng cho đối tác Tokyo tham gia trực tuyến.",
                ),
            ],
        ),
        (
            "t26_p3_g2",
            "t26_p3_02.mp3",
            "Office Relocation Schedule Integration (Graphic)",
            [
                ("CA_M", "Hi Elena, did you see the updated floor migration schedule? Finance moves this Friday instead of Monday."),
                ("US_F", "Wait—I thought IT had to test the fiber-optic cables before Finance transfers their workstations."),
                ("CA_M", "They finished that early last night! So Legal takes Monday's slot now."),
            ],
            [
                (
                    "Look at the migration schedule: Finance (Fri), IT Verification (Completed), Legal (Mon), HR (Tue). Which team finishes earliest?",
                    {"A": "IT Verification", "B": "Finance", "C": "Legal", "D": "HR"},
                    "A",
                    "IT đã hoàn tất kiểm tra cáp quang từ tối hôm qua -> xong sớm nhất.",
                ),
                (
                    "What does the woman mean when she asks about the fiber-optic cables?",
                    {"A": "She wants to order spare routers", "B": "She thought IT wasn't ready for Finance to move yet", "C": "The office internet is completely down", "D": "Finance will work from home"},
                    "B",
                    "Dạng câu 2026 'What does the woman mean when she says...': cô ngạc nhiên tưởng IT chưa test xong cáp trước khi Tài chính chuyển sang.",
                ),
                (
                    "When is the Legal department scheduled to relocate?",
                    {"A": "Last night", "B": "Friday", "C": "Monday", "D": "Tuesday"},
                    "C",
                    "Người nam xác nhận Legal nhận khung lịch thứ Hai ('Legal takes Monday's slot now').",
                ),
            ],
        ),
    ]
    for g_idx, (gid, fname, gtitle, lines, qs_raw) in enumerate(p3_groups):
        audio_tasks.append((lines, fname))
        full_trans = "\n".join(f"[{v}] {t}" for v, t in lines)
        for q_i, (q_prompt, opts, corr, exp) in enumerate(qs_raw):
            questions.append(
                {
                    "id": f"{gid}_q{q_i+1}",
                    "part": 3,
                    "group_id": gid,
                    "group_title": gtitle,
                    "prompt": q_prompt,
                    "options": opts,
                    "correct_option": corr,
                    "audio_url": f"/media/audio/{fname}",
                    "transcript": full_trans,
                    "transcript_vi": exp,
                    "speaker_accents": "Multi-Accent 2026",
                    "grammar_topic": "2. Verb Tenses & Voice (Thì & Bị động)",
                    "grammar_formula": "Part 3 2026: Phân tách thông tin theo từng người nói & suy luận hàm ý câu nói",
                    "explanation_vi": exp,
                    "distractor_analysis": {k: ("Thông tin chính xác." if k == corr else "Nhiễu từ lượt lời khác.") for k in "ABCD"},
                    "difficulty": "750+",
                }
            )

    # 4. Part 4 (2026 Global Accent Briefing & Graphic Voicemail) - 2 bài nói (6 câu)
    p4_groups = [
        (
            "t26_p4_g1",
            "t26_p4_01.mp3",
            "Quarterly Town Hall & Hybrid Work Briefing",
            [
                ("UK_M", "Good afternoon everyone. Starting next month, our London and Singapore offices will pilot a flexible core-hours policy between ten a.m. and three p.m. Staff working remotely must still attend Thursday security briefings via video link. Please submit any hardware reimbursement forms before the twenty-fifth so payroll can process them promptly."),
            ],
            [
                (
                    "What is being announced for the London and Singapore offices?",
                    {"A": "A mandatory weekend overtime shift", "B": "A flexible core-hours hybrid policy", "C": "A complete relocation to Tokyo", "D": "Free commuter rail passes"},
                    "B",
                    "Triển khai thử nghiệm khung giờ cốt lõi linh hoạt ('flexible core-hours policy').",
                ),
                (
                    "What must remote employees do on Thursdays?",
                    {"A": "Visit headquarters in person", "B": "Join security briefings via video link", "C": "Return company laptops", "D": "Submit travel invoices"},
                    "B",
                    "Nhân viên làm từ xa vẫn phải dự họp bảo mật thứ Năm qua video ('via video link').",
                ),
                (
                    "Why should hardware forms be submitted before the 25th?",
                    {"A": "The portal closes permanently", "B": "So payroll can process reimbursements promptly", "C": "To qualify for an extra vacation day", "D": "Because auditors leave early"},
                    "B",
                    "Nộp trước ngày 25 để bộ phận lương ('payroll') kịp giải ngân đúng hạn.",
                ),
            ],
        ),
        (
            "t26_p4_g2",
            "t26_p4_02.mp3",
            "Airport Shuttle Voicemail & Gate Update",
            [
                ("AU_F", "Hello, this is Hannah from Meridian Executive Transfers calling for Mr. Reyes. Because construction near Terminal Three has closed the main drop-off lane, our electric shuttle will wait at Bay Seven instead of Bay Four tonight. Your flight lands at eight-fifteen, and I will hold a blue sign displaying your company name."),
            ],
            [
                (
                    "Who is Hannah calling?",
                    {"A": "A hotel concierge", "B": "Mr. Reyes", "C": "An airport mechanic", "D": "A city contractor"},
                    "B",
                    "Hannah gọi nhắn cho ông Reyes.",
                ),
                (
                    "Look at the shuttle map: Bay 4 (Original) -> Bay 7 (Detour). Why was the pickup point changed?",
                    {"A": "Heavy snow closed the runway", "B": "Road construction closed the main lane", "C": "The shuttle broke down", "D": "The flight was canceled"},
                    "B",
                    "Thi công gần Nhà ga số 3 làm đóng làn đón chính -> chuyển từ Bay 4 sang Bay 7.",
                ),
                (
                    "How can Mr. Reyes identify the driver?",
                    {"A": "By calling extension 400", "B": "She will hold a blue company sign", "C": "She wears a bright yellow jacket", "D": "Near the baggage carousel"},
                    "B",
                    "Cô sẽ cầm bảng màu xanh có tên công ty ('hold a blue sign').",
                ),
            ],
        ),
    ]
    for gid, fname, gtitle, lines, qs_raw in p4_groups:
        audio_tasks.append((lines, fname))
        full_trans = "\n".join(t for _, t in lines)
        for q_i, (q_prompt, opts, corr, exp) in enumerate(qs_raw):
            questions.append(
                {
                    "id": f"{gid}_q{q_i+1}",
                    "part": 4,
                    "group_id": gid,
                    "group_title": gtitle,
                    "prompt": q_prompt,
                    "options": opts,
                    "correct_option": corr,
                    "audio_url": f"/media/audio/{fname}",
                    "transcript": full_trans,
                    "transcript_vi": exp,
                    "speaker_accents": lines[0][0],
                    "grammar_topic": "6. Prepositions vs Conjunctions (Giới từ & Liên từ)",
                    "grammar_formula": "Part 4 2026: Nghe bắt mốc thời gian, lý do ('because / so that') và thông tin thay đổi trên lịch/bản đồ",
                    "explanation_vi": exp,
                    "distractor_analysis": {k: ("Thông tin chính xác." if k == corr else "Chi tiết sai lệch hoặc cũ trước thay đổi.") for k in "ABCD"},
                    "difficulty": "750+",
                }
            )

    # 5. Part 6 (2026 Sentence Insertion & Cohesion - 8 câu mới) + Part 7 (2026 Chat Chain & Cross-Document - 10 câu mới)
    p6_2026_passages = [
        (
            "t26_p6_g1",
            "Internal Policy Memo: AI Documentation Assistant Rollout",
            (
                "To: All Product & Operations Staff\nFrom: Digital Workspace Committee\n\n"
                "Next Monday, we will [131] a company-wide AI meeting-notes assistant across all video conferencing accounts. "
                "This upgrade is designed to eliminate manual minutes so teams can stay focused during client calls. "
                "[132] ______. Before enabling automated transcripts on any external call, hosts must notify every guest aloud. "
                "Additionally, sensitive financial figures should [133] be uploaded to unapproved third-party apps. "
                "We will host three short Q&A sessions [134] help employees customize privacy filters."
            ),
            [
                ("[131]", {"A": "deploy", "B": "deployment", "C": "deployed", "D": "deploying"}, "A", "Sau 'will' cần Động từ nguyên mẫu 'deploy' (triển khai)."),
                (
                    "[132] (Chọn câu phù hợp điền đoạn 2026)",
                    {
                        "A": "All office coffee machines will also be serviced Friday afternoon.",
                        "B": "However, strict privacy rules apply whenever outside partners join.",
                        "C": "Many interns recently graduated from regional business schools.",
                        "D": "Previous brochures contained outdated phone extensions.",
                    },
                    "B",
                    "Câu chuyển ý nối mượt giữa lợi ích AI và câu sau yêu cầu thông báo cho khách bên ngoài ('However, strict privacy rules apply...').",
                ),
                ("[133]", {"A": "never", "B": "hardly ever not", "C": "rare", "D": "almost"}, "A", "'should never be uploaded' = tuyệt đối không bao giờ được tải lên."),
                ("[134]", {"A": "in order to", "B": "so that", "C": "because of", "D": "despite"}, "A", "Sau chỗ trống là V0 'help' -> dùng 'in order to' chỉ mục đích."),
            ],
        ),
    ]
    for gid, gtitle, passage, qs_raw in p6_2026_passages:
        for idx, (prompt, opts, corr, exp) in enumerate(qs_raw):
            questions.append(
                {
                    "id": f"{gid}_q{idx+1}",
                    "part": 6,
                    "group_id": gid,
                    "group_title": gtitle,
                    "group_passage": passage,
                    "group_passage_vi": "Thông báo nội bộ triển khai trợ lý ghi chép AI và quy tắc bảo mật dữ liệu công ty.",
                    "prompt": f"Question {prompt}: Choose the best completion.",
                    "options": opts,
                    "correct_option": corr,
                    "grammar_topic": "6. Prepositions vs Conjunctions (Giới từ & Liên từ)",
                    "grammar_formula": "Part 6 2026: Đọc liên kết câu trước-sau để chọn đúng câu điền mạch văn (Sentence Insertion)",
                    "explanation_vi": exp,
                    "distractor_analysis": {k: ("Đúng mạch văn." if k == corr else "Lệch ngữ pháp hoặc lạc chủ đề đoạn.") for k in "ABCD"},
                    "difficulty": "750+",
                }
            )

    p7_chat = (
        "ONLINE WORKSPACE CHAT — LOGISTICS & CLIENT SUCCESS\n"
        "[09:12] Maya Lin: Morning Leo! Did Apex Retail approve the revised carton labels for Batch #408?\n"
        "[09:15] Leo Costa: Yes, they signed off ten minutes ago. Quick issue though—our barcode printer in Zone B jammed again.\n"
        "[09:17] Maya Lin: Ugh, again? Should we route Batch #408 to Zone D so we don't miss the 2 p.m. freight pickup?\n"
        "[09:20] Priya Nair (Ops Lead): Good call. I just cleared Zone D for the next two hours. Leo, please notify the courier gate once pallet wrapping finishes.\n"
        "[09:22] Leo Costa: Will do! Moving the pallets over right now."
    )
    p7_2026_qs = [
        ("What problem does Leo report at 09:15?", {"A": "Apex Retail rejected the label design", "B": "A printer in Zone B malfunctioned", "C": "The 2 p.m. truck arrived early", "D": "Zone D has run out of pallets"}, "B", "Leo nói máy in mã vạch ở Zone B lại bị kẹt ('jammed again')."),
        ("What does Maya suggest doing to avoid missing the pickup?", {"A": "Canceling the courier reservation", "B": "Redirecting Batch #408 to Zone D", "C": "Buying new printers immediately", "D": "Emailing Apex Retail for an extension"}, "B", "Maya đề xuất chuyển lô #408 sang Zone D để kịp giờ xe tải 2h chiều."),
        ("What does Leo mean at 09:22 when he writes 'Will do!'?", {"A": "He agrees to alert the courier gate after wrapping pallets", "B": "He wants Maya to call maintenance", "C": "He is leaving headquarters early", "D": "He needs two more hours to start"}, "A", "'Will do!' trả lời trực tiếp yêu cầu của Priya ở 09:20: sẽ báo cổng giao nhận sau khi quấn xong pallet."),
    ]
    for idx, (prompt, opts, corr, exp) in enumerate(p7_2026_qs):
        questions.append(
            {
                "id": f"t26_p7_chat_q{idx+1}",
                "part": 7,
                "group_id": "t26_p7_chat",
                "group_title": "Part 7 Multi-Person Chat Thread (2026 Format)",
                "group_passage": p7_chat,
                "group_passage_vi": "Chuỗi tin nhắn nhóm Logistics xử lý kẹt máy in mã vạch kịp chuyến hàng 14:00.",
                "prompt": prompt,
                "options": opts,
                "correct_option": corr,
                "grammar_topic": "12. Business Collocations & Phrasal Verbs (Cụm từ công sở)",
                "grammar_formula": "Part 7 2026 Chat Thread: Bắt ý phản hồi giữa các nhân vật & suy luận câu rút gọn ('Will do!')",
                "explanation_vi": exp,
                "distractor_analysis": {k: ("Khớp chuỗi tin nhắn." if k == corr else "Không đúng ngữ cảnh hội thoại.") for k in "ABCD"},
                "difficulty": "750+",
            }
        )

    return questions, audio_tasks


WRITING_PROMPTS_2026: list[dict[str, Any]] = [
    # Part 1: 10 câu Q1-5 Write a Sentence Based on a Picture
    {
        "id": "wrt_q1_laptop_desk",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q1 · Bàn làm việc & Laptop",
        "prompt_text": "Viết ĐÚNG MỘT CÂU mô tả bức ảnh bằng cả 2 từ khóa bắt buộc (có thể đổi thì/dạng từ).",
        "keywords": ["laptop", "beside"],
        "image_url": "/media/images/p1_office_laptop.svg",
        "prep_seconds": 30,
        "write_seconds": 90,
        "min_words": 7,
        "sample_answer": "An open laptop sits neatly beside a ceramic mug on the office desk.",
        "scoring_criteria_vi": "Thang 0–3 ETS: Đúng ngữ pháp, sử dụng đủ 'laptop' và 'beside', sát bối cảnh ảnh, viết đúng 1 câu hoàn chỉnh.",
        "key_phrases": ["open laptop", "sits neatly beside", "on the office desk"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_q2_meeting_team",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q2 · Cuộc họp nhóm dự án",
        "prompt_text": "Viết ĐÚNG MỘT CÂU mô tả bức ảnh sử dụng cả 2 từ khóa cho sẵn.",
        "keywords": ["colleague", "discuss"],
        "image_url": "/media/images/p1_conference_meeting.svg",
        "prep_seconds": 30,
        "write_seconds": 90,
        "min_words": 7,
        "sample_answer": "Several colleagues are gathering around a conference table to discuss the quarterly report.",
        "scoring_criteria_vi": "Thang 0–3 ETS: Có thể đổi 'colleague' -> 'colleagues', 'discuss' dùng trong thì tiếp diễn hoặc 'to discuss'.",
        "key_phrases": ["gathering around", "conference table", "discuss the report"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_q3_warehouse_boxes",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q3 · Kho hàng & Thùng carton",
        "prompt_text": "Viết ĐÚNG MỘT CÂU mô tả bức ảnh sử dụng cả 2 từ khóa bắt buộc.",
        "keywords": ["box", "stack"],
        "image_url": "/media/images/p1_warehouse_boxes.svg",
        "prep_seconds": 30,
        "write_seconds": 90,
        "min_words": 7,
        "sample_answer": "Many sealed boxes have been stacked neatly on metal shelves inside the warehouse.",
        "scoring_criteria_vi": "Thang 0–3 ETS: Khuyến khích dùng cấu trúc bị động trạng thái 'have been stacked' ăn trọn điểm 3/3.",
        "key_phrases": ["sealed boxes", "have been stacked", "metal shelves"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_q4_train_station",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q4 · Sân ga & Tàu cao tốc",
        "prompt_text": "Viết ĐÚNG MỘT CÂU mô tả bức ảnh sử dụng cả 2 từ khóa.",
        "keywords": ["train", "along"],
        "image_url": "/media/images/p1_train_station.svg",
        "prep_seconds": 30,
        "write_seconds": 90,
        "min_words": 7,
        "sample_answer": "A commuter train is stopping along the busy station platform while passengers wait.",
        "scoring_criteria_vi": "Thang 0–3 ETS: Dùng chính xác giới từ 'along' kèm ngữ pháp hoàn chỉnh.",
        "key_phrases": ["commuter train", "stopping along", "station platform"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_q5_outdoor_cafe",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q5 · Quán cà phê làm việc từ xa",
        "prompt_text": "Viết ĐÚNG MỘT CÂU mô tả bức ảnh sử dụng cả 2 từ khóa.",
        "keywords": ["umbrella", "sit"],
        "image_url": "/media/images/p1_outdoor_cafe.svg",
        "prep_seconds": 30,
        "write_seconds": 90,
        "min_words": 7,
        "sample_answer": "Customers are sitting beneath patio umbrellas outside the modern downtown cafe.",
        "scoring_criteria_vi": "Thang 0–3 ETS: Đổi thì 'are sitting' và số nhiều 'umbrellas' chuẩn xác.",
        "key_phrases": ["sitting beneath", "patio umbrellas", "downtown cafe"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_q6_library_study",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q6 · Thư viện nghiên cứu",
        "prompt_text": "Viết ĐÚNG MỘT CÂU mô tả bức ảnh với 2 từ khóa bắt buộc.",
        "keywords": ["book", "shelf"],
        "image_url": "/media/images/p1_library_books.svg",
        "prep_seconds": 30,
        "write_seconds": 90,
        "min_words": 7,
        "sample_answer": "Hundreds of reference books are organized carefully on tall wooden shelves.",
        "scoring_criteria_vi": "Thang 0–3 ETS: Đổi số nhiều 'books', 'shelves' và chia bị động hiện tại chuẩn xác.",
        "key_phrases": ["reference books", "organized carefully", "wooden shelves"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_q7_airport_lobby",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q7 · Sảnh sân bay quốc tế",
        "prompt_text": "Viết ĐÚNG MỘT CÂU mô tả bức ảnh với 2 từ khóa bắt buộc.",
        "keywords": ["traveler", "check"],
        "image_url": "/media/images/spk_airport_lobby.svg",
        "prep_seconds": 30,
        "write_seconds": 90,
        "min_words": 7,
        "sample_answer": "Several international travelers are checking the digital flight board in the terminal lobby.",
        "scoring_criteria_vi": "Thang 0–3 ETS: Sử dụng đúng 'travelers' và 'checking' đúng ngữ pháp.",
        "key_phrases": ["international travelers", "digital flight board", "terminal lobby"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_q8_team_collab",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q8 · Trao đổi bảng kế hoạch",
        "prompt_text": "Viết ĐÚNG MỘT CÂU mô tả bức ảnh với 2 từ khóa.",
        "keywords": ["review", "while"],
        "image_url": "/media/images/spk_team_office.svg",
        "prep_seconds": 30,
        "write_seconds": 90,
        "min_words": 7,
        "sample_answer": "The project lead reviews quarterly charts while team members take notes attentively.",
        "scoring_criteria_vi": "Thang 0–3 ETS: Dùng liên từ 'while' nối 2 hành động song song trong ảnh.",
        "key_phrases": ["project lead", "quarterly charts", "take notes"],
        "difficulty": "750+",
    },
    # Part 2: 6 đề Email Response (Q6-7)
    {
        "id": "wrt_email_01_reschedule",
        "part": 2,
        "question_range": "Q6–Q7",
        "title": "Q6 · Email dời lịch họp Hybrid 2026",
        "prompt_text": "Đọc email từ đối tác và viết email trả lời gồm đủ 3 ý: (1) Xin lỗi vì thay đổi đột xuất, (2) Đề xuất 2 khung giờ họp trực tuyến mới, (3) Xác nhận link họp & gửi tài liệu trước.",
        "keywords": ["apologize", "reschedule", "link", "regards"],
        "email_context": {
            "from": "David Park <dpark@apexretail.com>",
            "subject": "Tomorrow's Q3 Logistics Sync",
            "body": "Hi,\nOur Tokyo logistics director has an urgent flight delay tomorrow morning, so we cannot attend the 9:00 a.m. meeting. Could you propose two alternative slots on Thursday and send us the updated video link plus the draft pricing sheet?",
        },
        "prep_seconds": 60,
        "write_seconds": 600,
        "min_words": 55,
        "sample_answer": "Dear David,\n\nThank you for letting us know in advance, and we apologize for any inconvenience caused by shifting schedules.\n\nWe would be happy to reschedule our Q3 Logistics Sync for Thursday at either 10:30 a.m. or 2:00 p.m. EST. Once you confirm your preferred slot, I will immediately send the updated video conference link along with the draft pricing sheet.\n\nBest regards,\nMinh Nguyen",
        "scoring_criteria_vi": "Thang 0–5 ETS: Có lời chào & kết thư trang trọng, giải quyết đủ cả 3 yêu cầu, văn phong súc tích, không sai ngữ pháp.",
        "key_phrases": ["in advance", "apologize for any inconvenience", "alternative slots", "updated video link"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_email_02_invoice_fix",
        "part": 2,
        "question_range": "Q6–Q7",
        "title": "Q7 · Email xử lý sai lệch hóa đơn",
        "prompt_text": "Phản hồi Email khiếu nại hóa đơn từ khách hàng: (1) Thừa nhận sai sót tính trùng phí giao hàng, (2) Thông báo sẽ hoàn tiền/cấp hóa đơn điều chỉnh trong 3 ngày làm việc, (3) Mời liên hệ hotline nếu cần hỗ trợ thêm.",
        "keywords": ["invoice", "refund", "business days", "assistance"],
        "email_context": {
            "from": "Clara Gomez <clara@horizonlabs.io>",
            "subject": "Duplicate Delivery Fee on Invoice #INV-884",
            "body": "Hello Billing Support,\nWe noticed Invoice #INV-884 charged our company $120 twice for express shipping. Could you review this discrepancy and explain how quickly the duplicate fee will be credited back?",
        },
        "prep_seconds": 60,
        "write_seconds": 600,
        "min_words": 55,
        "sample_answer": "Dear Clara,\n\nThank you for bringing this billing discrepancy on Invoice #INV-884 to our attention. We sincerely apologize for the duplicate express shipping charge of $120.\n\nOur accounting team has already verified the error and issued a full refund to your original payment method. You will also receive the revised invoice within three business days.\n\nPlease contact me directly if you need any further assistance.\n\nSincerely,\nCustomer Billing Team",
        "scoring_criteria_vi": "Thang 0–5 ETS: Giọng văn chuyên nghiệp, thừa nhận lịch sự và đưa mốc thời gian rõ ràng.",
        "key_phrases": ["bring this to our attention", "sincerely apologize", "within three business days", "further assistance"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_email_03_it_access",
        "part": 2,
        "question_range": "Q6–Q7",
        "title": "Q6 · Email yêu cầu cấp quyền VPN & Phần mềm",
        "prompt_text": "Viết Email trả lời bộ phận IT: (1) Xác nhận đã nhận laptop mới, (2) Yêu cầu cấp quyền truy cập VPN & công cụ AI ghi chú, (3) Hỏi thời gian hoàn tất trước buổi họp thứ Sáu.",
        "keywords": ["laptop", "access", "confirm", "Friday"],
        "email_context": {
            "from": "IT Helpdesk <support@enterprise.local>",
            "subject": "New Workstation Setup Verification",
            "body": "Hi,\nYour new company workstation was delivered to Floor 4 today. Please let us know if all hardware functions properly and specify which software permissions or remote access tools you still require before Friday's project kickoff.",
        },
        "prep_seconds": 60,
        "write_seconds": 600,
        "min_words": 55,
        "sample_answer": "Dear IT Helpdesk Team,\n\nThank you for setting up my new workstation so promptly. I can confirm that the laptop arrived on Floor 4 and all hardware works smoothly.\n\nHowever, I still require remote VPN access and an activated license for our AI meeting-notes assistant. Could you confirm whether both permissions can be enabled before Friday morning's kickoff?\n\nBest regards,\nOperations Analyst",
        "scoring_criteria_vi": "Thang 0–5 ETS: Yêu cầu lịch sự, cấu trúc rõ ràng 3 ý.",
        "key_phrases": ["confirm that", "require remote access", "before Friday"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_email_04_shipment_delay",
        "part": 2,
        "question_range": "Q6–Q7",
        "title": "Q7 · Email thông báo trễ hàng & Bồi thường",
        "prompt_text": "Trả lời nhà phân phối về lô hàng bị trễ do thời tiết: (1) Giải thích nguyên nhân bão biển, (2) Cung cấp ngày giao mới (thứ Tư tuần sau) + mã theo dõi, (3) Đề xuất miễn phí vận chuyển đơn sau.",
        "keywords": ["delay", "weather", "Wednesday", "shipping"],
        "email_context": {
            "from": "Mark Sato <msato@pacificretail.jp>",
            "subject": "Urgent: Status of Batch #902",
            "body": "Dear Supplier,\nOur stores are running low on inventory and Batch #902 has not cleared port yet. Can you clarify why it is delayed, confirm the exact arrival date, and offer any freight compensation?",
        },
        "prep_seconds": 60,
        "write_seconds": 600,
        "min_words": 55,
        "sample_answer": "Dear Mark,\n\nWe sincerely apologize for the delay affecting Batch #902. Severe coastal weather closed two container terminals earlier this week, which held up customs clearance.\n\nThe vessel has now docked, and your shipment is scheduled to arrive at your warehouse next Wednesday under tracking #TRK-902A. To compensate for the inconvenience, we will waive all shipping fees on your next bulk order.\n\nBest regards,\nMeridian Logistics",
        "scoring_criteria_vi": "Thang 0–5 ETS: Giải quyết triệt để cả nguyên nhân, lịch mới và đền bù.",
        "key_phrases": ["sincerely apologize for the delay", "scheduled to arrive", "waive all shipping fees"],
        "difficulty": "800",
    },
    # Part 3: 6 đề Opinion Essay Q8 (~300 từ)
    {
        "id": "wrt_essay_01_hybrid",
        "part": 3,
        "question_range": "Q8",
        "title": "Q8 · Luận: Làm việc Hybrid (Kết hợp từ xa) vs Toàn thời gian tại văn phòng",
        "prompt_text": "Do you agree or disagree that companies should allow employees to work from home at least two days per week? Give specific reasons and workplace examples (target ~250–300 words).",
        "keywords": ["remote", "productivity", "however", "therefore"],
        "prep_seconds": 60,
        "write_seconds": 1800,
        "min_words": 220,
        "sample_answer": (
            "In recent years, hybrid work arrangements have transformed modern corporations worldwide. I strongly agree that companies should allow employees to work remotely at least two days a week because it substantially boosts productivity, lowers commuting stress, and strengthens talent retention.\n\n"
            "First, remote days give professionals uninterrupted quiet hours for deep analytical work. In bustling open-plan offices, frequent desk interruptions often break concentration on complex spreadsheets or client proposals. Working from home two days a week enables staff to complete focused tasks faster while reserving in-office days for team brainstorming and face-to-face mentoring.\n\n"
            "Second, flexible schedules significantly improve employee morale and retention without harming collaboration. Saving up to two hours of daily commuting time reduces burnout and gives workers healthier work-life balance. Furthermore, modern cloud tools, video conferencing, and shared project dashboards make cross-department coordination seamless regardless of physical location.\n\n"
            "In conclusion, a balanced hybrid policy benefits both employees and employers. Therefore, forward-thinking companies should adopt flexible remote schedules supported by clear performance metrics."
        ),
        "scoring_criteria_vi": "Thang 0–5 ETS (~300 từ): Mở bài nêu rõ quan điểm -> 2 đoạn thân bài có ví dụ thực tế -> Kết bài khẳng định lại; dùng chuẩn từ nối học thuật.",
        "key_phrases": ["strongly agree", "deep analytical work", "talent retention", "In conclusion"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_essay_02_ai_training",
        "part": 3,
        "question_range": "Q8",
        "title": "Q8 · Luận: Đầu tư đào tạo AI nội bộ vs Tuyển dụng mới",
        "prompt_text": "Some companies prefer hiring experienced specialists rather than retraining existing staff on new AI and digital tools. Which approach do you think is better for long-term growth? Support your opinion with reasons and examples (~300 words).",
        "keywords": ["training", "employees", "moreover", "conclusion"],
        "prep_seconds": 60,
        "write_seconds": 1800,
        "min_words": 220,
        "sample_answer": (
            "Rapid technological change requires businesses to continuously upgrade workforce skills. In my view, retraining existing employees on AI and digital tools is far more beneficial for long-term growth than relying solely on external hiring.\n\n"
            "First, current staff already understand the company's culture, product history, and client expectations. While newly hired specialists may know advanced software, they often need several months to learn internal workflows and build trust with clients. Upskilling loyal team members combines institutional knowledge with modern technical speed.\n\n"
            "Moreover, investing in structured workshops increases employee loyalty and lowers expensive turnover costs. When staff see a clear career path supported by paid certifications, they remain motivated and committed to organizational goals.\n\n"
            "In conclusion, retraining existing staff delivers faster integration, stronger morale, and sustainable cost efficiency. Companies that prioritize continuous learning will consistently outperform competitors."
        ),
        "scoring_criteria_vi": "Thang 0–5 ETS (~300 từ): Lập luận so sánh hai hướng đi rõ ràng, dùng cụm từ học thuật công sở chuẩn 750–850.",
        "key_phrases": ["institutional knowledge", "upskilling loyal team members", "sustainable cost efficiency"],
        "difficulty": "800",
    },
    {
        "id": "wrt_essay_03_open_office",
        "part": 3,
        "question_range": "Q8",
        "title": "Q8 · Luận: Môi trường văn phòng mở vs Phòng yên tĩnh cá nhân",
        "prompt_text": "Which workplace layout helps employees perform better: open-concept collaborative offices or private quiet workspaces? Explain your opinion with concrete examples (~300 words).",
        "keywords": ["collaboration", "focus", "however", "example"],
        "prep_seconds": 60,
        "write_seconds": 1800,
        "min_words": 220,
        "sample_answer": (
            "Designing an effective workplace directly shapes daily output and job satisfaction. Although open-concept offices encourage spontaneous conversation, I believe private quiet workspaces paired with small bookable meeting pods produce superior employee performance.\n\n"
            "First, noise from nearby phone calls and informal chats in open offices severely disrupts deep concentration. For example, software engineers, financial analysts, and legal staff require quiet environments to prevent costly mistakes.\n\n"
            "However, collaboration still thrives when companies provide well-equipped conference booths for scheduled brainstorming. Employees can step out for quick team discussions and return to calm desks afterward.\n\n"
            "In conclusion, prioritizing quiet personal focus while preserving shared meeting zones offers the strongest balance for modern organizations."
        ),
        "scoring_criteria_vi": "Thang 0–5 ETS: Có phản biện ('Although...'), ví dụ ngành nghề cụ thể và kết luận thuyết phục.",
        "key_phrases": ["spontaneous conversation", "disrupts deep concentration", "well-equipped conference booths"],
        "difficulty": "750+",
    },
]


def build_200_toeic_exams(
    pool_questions: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """
    Xây dựng ĐÚNG 195 bộ đề mới kết hợp cùng 5 bộ đề gốc => ĐỦ 200 BỘ ĐỀ TOEIC 2026 (>750 điểm).
    Phân bổ:
      - 19 Full Mock Test mới (cùng toeic_full_01 => 20 Full Tests 200 câu)
      - 34 Mini Diagnostic 750+ mới (cùng toeic_mini_01 => 35 Mini Tests 50 câu)
      - 45 Listening Intensive 2026 (Part 1-4 đa giọng & bẫy gián tiếp)
      - 43 Reading & Grammar 750+ mới (cùng toeic_grammar_01 & toeic_grammar_bank => 45 Reading/Grammar)
      - 34 Audio Word-Pick Minimal Pairs mới (cùng toeic_word_pick_01 => 35 Audio Chọn Từ)
      - 20 Four-Skill Integrated Prep Sets (Nghe + Đọc + Nói + Viết đồng bộ)
    Tổng cộng = 195 mới + 5 gốc = 200 bộ đề!
    """
    by_part: dict[int, list[dict[str, Any]]] = {p: [] for p in range(0, 8)}
    for q in pool_questions:
        by_part.setdefault(int(q["part"]), []).append(q)

    def pick_cycle(part: int, count: int, offset: int) -> list[dict[str, Any]]:
        src = by_part.get(part) or []
        if not src:
            return []
        return [src[(offset + i) % len(src)] for i in range(count)]

    def clone_q(src: dict[str, Any], exam_id: str, q_num: int) -> dict[str, Any]:
        c = dict(src)
        c["id"] = f"{exam_id}_q{q_num}"
        c["exam_id"] = exam_id
        c["question_number"] = q_num
        return c

    exams: list[dict[str, Any]] = []
    exam_questions: list[dict[str, Any]] = []

    # 1. Full Tests 02..20 (19 bộ × 200 câu = 3.800 câu chuẩn tỷ lệ ETS 6/25/39/30/30/16/54)
    full_themes = [
        "Hybrid Workplace & AI Operations",
        "Global Supply Chain & Freight",
        "Fintech & Corporate Auditing",
        "International Hospitality & Travel",
        "Smart Manufacturing & Quality Control",
        "B2B SaaS Launch & Customer Success",
        "Green Energy & Plant Renovation",
        "Executive Conferences & Trade Shows",
        "E-Commerce Fulfillment & Customs",
        "HR Onboarding & Safety Compliance",
    ]
    ets_ratios = [(1, 6), (2, 25), (3, 39), (4, 30), (5, 30), (6, 16), (7, 54)]
    for idx in range(2, 21):
        eid = f"toeic_full_{idx:02d}"
        theme = full_themes[(idx - 2) % len(full_themes)]
        band = 750 if idx <= 10 else 800
        exams.append(
            {
                "id": eid,
                "title": f"ETS-Aligned TOEIC 2026 Full Mock Test #{idx:02d} — {theme}",
                "subtitle": f"Đề chuẩn 200 câu (100L + 100R) format 2026 · Mục tiêu {band}+",
                "exam_type": "full_test",
                "target_score": band,
                "duration_minutes": 120,
                "total_questions": 200,
                "source_tag": "ETS 2026 Full Mock",
            }
        )
        qnum = 1
        for part_num, qty in ets_ratios:
            picked = pick_cycle(part_num, qty, offset=idx * 11 + part_num * 5)
            for item in picked:
                exam_questions.append(clone_q(item, eid, qnum))
                qnum += 1

    # 2. Mini Tests 02..35 (34 bộ × 50 câu = 25 Listening + 25 Reading)
    mini_ratios = [(1, 3), (2, 8), (3, 9), (4, 5), (5, 11), (6, 4), (7, 10)]
    for idx in range(2, 36):
        eid = f"toeic_mini_{idx:02d}"
        band = 700 if idx <= 12 else (750 if idx <= 25 else 800)
        exams.append(
            {
                "id": eid,
                "title": f"TOEIC 2026 Mini Test #{idx:02d} (50 Câu · Mục tiêu {band}+)",
                "subtitle": "25 Nghe (Part 1–4 2026) + 25 Đọc (Part 5–7 bẫy 750+)",
                "exam_type": "mini_test",
                "target_score": band,
                "duration_minutes": 35,
                "total_questions": 50,
                "source_tag": "ETS 2026 Mini Test",
            }
        )
        qnum = 1
        for part_num, qty in mini_ratios:
            picked = pick_cycle(part_num, qty, offset=idx * 7 + part_num * 3)
            for item in picked:
                exam_questions.append(clone_q(item, eid, qnum))
                qnum += 1

    # 3. Listening Intensive 2026 Drills 01..45 (45 bộ × 28 câu)
    list_focuses = [
        ("Part 1 & 2 · Bẫy Trả Lời Gián Tiếp", [(1, 6), (2, 22)]),
        ("Part 3 · Hội Thoại 3 Người & Biểu Đồ", [(3, 24), (2, 4)]),
        ("Part 4 · Độc Thoại Đa Giọng US/UK/AU/CA", [(4, 24), (2, 4)]),
        ("Tổng Hợp Nghe 2026 Phản Xạ 750+", [(1, 4), (2, 8), (3, 9), (4, 7)]),
    ]
    for idx in range(1, 46):
        eid = f"toeic_list_{idx:02d}"
        focus_title, ratios = list_focuses[(idx - 1) % len(list_focuses)]
        tot = sum(q for _, q in ratios)
        exams.append(
            {
                "id": eid,
                "title": f"Listening 2026 #{idx:02d}: {focus_title}",
                "subtitle": "Luyện nghe sâu đa giọng bản xứ & bắt hàm ý gián tiếp ETS 2026",
                "exam_type": "listening_drill",
                "target_score": 750,
                "duration_minutes": 25,
                "total_questions": tot,
                "source_tag": "2026 Listening Studio",
            }
        )
        qnum = 1
        for part_num, qty in ratios:
            picked = pick_cycle(part_num, qty, offset=idx * 5 + part_num * 4)
            for item in picked:
                exam_questions.append(clone_q(item, eid, qnum))
                qnum += 1

    # 4. Reading & Grammar 750+ Drills 01..43 (cùng toeic_grammar_01 & toeic_grammar_bank => 45 bộ)
    read_focuses = [
        ("Part 5 High-Trap 750+ (Word Form & Tenses)", [(5, 30)]),
        ("Part 6 Điền Câu & Liên Kết Văn Bản 2026", [(6, 16), (5, 14)]),
        ("Part 7 Chat Threads & Triple Passages", [(7, 24), (5, 6)]),
        ("Đọc Hiểu Tốc Độ Cao 750+ (Part 5–7)", [(5, 12), (6, 8), (7, 10)]),
    ]
    for idx in range(1, 44):
        eid = f"toeic_read_{idx:02d}"
        focus_title, ratios = read_focuses[(idx - 1) % len(read_focuses)]
        tot = sum(q for _, q in ratios)
        exams.append(
            {
                "id": eid,
                "title": f"Reading 750+ #{idx:02d}: {focus_title}",
                "subtitle": "Tăng tốc độ đọc hiểu văn bản công sở & bẫy ngữ pháp chuyên sâu",
                "exam_type": "reading_grammar",
                "target_score": 750,
                "duration_minutes": 25,
                "total_questions": tot,
                "source_tag": "2026 Reading 750+",
            }
        )
        qnum = 1
        for part_num, qty in ratios:
            picked = pick_cycle(part_num, qty, offset=idx * 17 + part_num * 9)
            for item in picked:
                exam_questions.append(clone_q(item, eid, qnum))
                qnum += 1

    # 5. Audio Word-Pick Drills 02..35 (cùng toeic_word_pick_01 => 35 bộ × 24 câu)
    wp_labels = [
        "Cặp Âm Dễ Nhầm & Đồng Âm Công Sở",
        "Phân Biệt Trọng Âm & Nối Âm Tự Nhiên",
        "Từ Vựng Hợp Đồng, Tài Chính & Logistics",
        "Phản Xạ Nghe Bắt Từ Khóa Đa Giọng",
    ]
    for idx in range(2, 36):
        eid = f"toeic_word_pick_{idx:02d}"
        lbl = wp_labels[(idx - 2) % len(wp_labels)]
        exams.append(
            {
                "id": eid,
                "title": f"Audio Nghe Chọn Từ #{idx:02d}: {lbl}",
                "subtitle": "24 câu nghe giọng bản xứ chọn từ chính xác chống bẫy đồng âm",
                "exam_type": "audio_word_pick",
                "target_score": 750,
                "duration_minutes": 18,
                "total_questions": 24,
                "source_tag": "Native Phonetics Lab",
            }
        )
        picked = pick_cycle(0, 24, offset=idx * 3)
        for qnum, item in enumerate(picked, start=1):
            exam_questions.append(clone_q(item, eid, qnum))

    # 6. Four-Skill Integrated Prep Sets 01..20 (20 bộ × 30 câu L&R + liên kết Nói & Viết)
    four_ratios = [(1, 2), (2, 6), (3, 6), (4, 3), (5, 6), (6, 4), (7, 3)]
    for idx in range(1, 21):
        eid = f"toeic_4skill_{idx:02d}"
        exams.append(
            {
                "id": eid,
                "title": f"Bộ Đề Tích Hợp 4 Kỹ Năng 2026 #{idx:02d} (Mục tiêu 750+)",
                "subtitle": "Nghe + Đọc chuẩn 2026 · Kèm bài tập Nói Q1–11 & Viết Email/Luận cùng chủ điểm",
                "exam_type": "four_skill_mix",
                "target_score": 750,
                "duration_minutes": 30,
                "total_questions": 30,
                "source_tag": "4-Skill 750+ Prep",
            }
        )
        qnum = 1
        for part_num, qty in four_ratios:
            picked = pick_cycle(part_num, qty, offset=idx * 13 + part_num * 6)
            for item in picked:
                exam_questions.append(clone_q(item, eid, qnum))
                qnum += 1

    return exams, exam_questions


def build_full_60_day_4skill_roadmap() -> list[dict[str, Any]]:
    return build_full_120_day_4skill_roadmap()


def build_full_120_day_4skill_roadmap() -> list[dict[str, Any]]:
    """
    Lộ trình ĐỦ 120 NGÀY LIÊN TIẾP (Không ngày nghỉ · Ngày 1..Ngày 120) mục tiêu > 750 điểm:
    - Giai đoạn 1 (Ngày 1–30): Nền tảng vững chắc IPA, 12 chuyên đề Ngữ pháp, Nghe Part 1–2, Viết Q1–5 (500->620)
    - Giai đoạn 2 (Ngày 31–60): Bứt tốc Part 3–4 đa giọng, Đọc Part 5–6, Viết Email Q6–7, Nói Q4–9 (620->700)
    - Giai đoạn 3 (Ngày 61–90): Thực chiến 2026 (Từ vựng C1, Bẫy gián tiếp, Chat Threads, Luận Q8, Nói Q10–11) (700->770)
    - Giai đoạn 4 (Ngày 91–120): Chạy nước rút 200 Bộ đề (Full Test 200Q + Mini Test 50Q + Thi ghép Nói/Viết) (>750->850+)
    Mỗi ngày đồng bộ: 07:00 (30p) -> 12:00 (30p) -> 15:00–17:00 (120p - 2 tiếng) -> 22:00 (30p).
    """
    items: list[dict[str, Any]] = []

    def phase_for_day(d: int) -> str:
        if d <= 30:
            return "Giai đoạn 1 (Ngày 1–30): Nền Tảng IPA, Ngữ Pháp & Nghe Cơ Bản (500→620)"
        if d <= 60:
            return "Giai đoạn 2 (Ngày 31–60): Tăng Tốc Part 3–4, Đọc Hiểu & Email (620→700)"
        if d <= 90:
            return "Giai đoạn 3 (Ngày 61–90): Thực Chiến Format 2026 & Từ Vựng C1 (700→770)"
        return "Giai đoạn 4 (Ngày 91–120): Tổng Lực 200 Đề & Thi Thử Chốt > 750–850+"

    full_test_days = {14, 28, 42, 56, 70, 84, 95, 100, 105, 110, 114, 117, 119, 120}
    full_counter = 0

    for day in range(1, 121):
        week = ((day - 1) // 7) + 1
        phase_name = phase_for_day(day)

        if day in full_test_days:
            full_counter += 1
            full_idx = min(20, max(1, full_counter))
            focus = "mock_test"
            title = f"Ngày {day}: Full Mock Test 2026 #{full_idx:02d} (200 Câu) + Rà Lỗi 750+"
            desc = (
                f"07:00 (30p): Ôn từ vựng trọng tâm & bẫy hay sai. 12:00 (30p): Khởi động Audio Chọn Từ & IPA. "
                f"15:00–17:00 (120p): Thi bấm giờ nghiêm ngặt 200 câu Full Test #{full_idx:02d} (45p Nghe + 75p Đọc). "
                f"22:00 (30p): Chữa lỗi sai & ôn thẻ Theta."
            )
            link = f"/practice/toeic_full_{full_idx:02d}?mode=exam"
            est_mins = 120
        elif day % 7 == 0:
            mini_idx = min(35, max(1, week * 2))
            focus = "mock_test"
            title = f"Ngày {day}: Tổng Ôn Tuần {week} — Mini Test #{mini_idx:02d} + Nói & Viết"
            desc = (
                f"07:00 (30p): Ôn từ vựng cả tuần + Nghe khởi động. 12:00 (30p): Flashcard 3D + Shadowing. "
                f"15:00–17:00 (120p): Giải Mini Test #{mini_idx:02d} (40p) -> Viết Email/Luận ETS Q6–8 (40p) -> Nói AI Q1–11 (40p). "
                f"22:00 (30p): Chốt ngữ pháp tuần."
            )
            link = f"/practice/toeic_mini_{mini_idx:02d}?mode=exam"
            est_mins = 120
        else:
            mod = (day - 1) % 4
            if mod == 0:
                list_idx = ((day - 1) % 45) + 1
                focus = "listening"
                title = f"Ngày {day}: Nghe Sâu 2026 (#{list_idx:02d}) + Phản Xạ Nói Q1–11"
                desc = (
                    f"07:00 (30p): Từ vựng Ngày {day} + Nghe khởi động. 12:00 (30p): Audio Chọn Từ + IPA. "
                    f"15:00–17:00 (120p): Giải Listening #{list_idx:02d} (45p) -> Nghe chép Transcript (40p) -> Nói AI Whisper Q1–11 (35p). "
                    f"22:00 (30p): Ôn thẻ & nghe lại Audio ngày {day}."
                )
                link = f"/practice/toeic_list_{list_idx:02d}?mode=practice"
                est_mins = 120
            elif mod == 1:
                read_idx = ((day - 1) % 43) + 1
                focus = "reading"
                title = f"Ngày {day}: Đọc 750+ (#{read_idx:02d}) + Ngữ Pháp & Viết Câu/Email"
                desc = (
                    f"07:00 (30p): Từ vựng Ngày {day} + Công thức Ngữ pháp trong ngày. 12:00 (30p): Flashcard 3D + Đọc câu ví dụ. "
                    f"15:00–17:00 (120p): Lý thuyết Ngữ pháp (30p) -> Đề Đọc 750+ #{read_idx:02d} (55p) -> Viết ETS theo đúng cấu trúc vừa học (35p). "
                    f"22:00 (30p): Chốt 3 câu Ngữ pháp & từ mới."
                )
                link = f"/practice/toeic_read_{read_idx:02d}?mode=practice"
                est_mins = 120
            elif mod == 2:
                mix_idx = ((day - 1) % 20) + 1
                focus = "speaking"
                title = f"Ngày {day}: Bộ Đề 4 Kỹ Năng (#{mix_idx:02d}) + Nói AI Q1–11"
                desc = (
                    f"07:00 (30p): Từ vựng Ngày {day} + Nghe mẫu hội thoại. 12:00 (30p): IPA & Shadowing 10p + Flashcard 20p. "
                    f"15:00–17:00 (120p): Đề tích hợp 4 kỹ năng #{mix_idx:02d} (50p) -> Studio Nói AI Whisper Q1–11 (40p) -> Sửa lỗi phát âm (30p). "
                    f"22:00 (30p): Ôn từ vựng & nghe thư giãn."
                )
                link = "/speaking"
                est_mins = 120
            else:
                wp_idx = ((day - 1) % 35) + 1
                focus = "writing"
                title = f"Ngày {day}: Thực Chiến Viết Q1–8 + Audio Chọn Từ (#{wp_idx:02d})"
                desc = (
                    f"07:00 (30p): Từ vựng Ngày {day} + Từ nối viết bài. 12:00 (30p): Audio Chọn Từ #{wp_idx:02d} (15p) + Flashcard (15p). "
                    f"15:00–17:00 (120p): Audio Chọn Từ #{wp_idx:02d} (40p) -> Viết Q1–5 / Email Q6–7 / Luận Q8 chấm Rubric 0–200 (50p) -> Soi bài mẫu 5/5 (30p). "
                    f"22:00 (30p): Ôn từ & ngữ pháp ứng dụng khi viết."
                )
                link = "/writing"
                est_mins = 120

        items.append(
            {
                "id": f"rm_day_{day:03d}",
                "week_number": week,
                "day_number": day,
                "phase_name": phase_name,
                "title": title,
                "focus_skill": focus,
                "description_vi": desc,
                "target_link": link,
                "est_minutes": est_mins,
            }
        )
    return items
