from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from urllib.parse import quote

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from db.database import get_connection, init_db

# Quy hoạch 107 nhãn rời rạc về đúng 12 Chủ Đề Từ Vựng Cốt Lõi, rõ ràng, dễ học
CORE_VOCAB_TOPICS: list[dict[str, str]] = [
    {
        "topic": "Office & Meetings",
        "title_vi": "Văn phòng, Lịch họp & Quy trình",
        "summary_vi": "Từ vựng cốt lõi về họp hành, tài liệu, email nội bộ, thiết bị và lịch trình công sở.",
    },
    {
        "topic": "IT, Tech & Digital",
        "title_vi": "Công nghệ, IT, Phần mềm & AI",
        "summary_vi": "Từ vựng chuyên ngành phần mềm, hạ tầng mạng, bảo mật, dữ liệu và làm việc số.",
    },
    {
        "topic": "Finance & Accounting",
        "title_vi": "Tài chính, Hóa đơn & Ngân sách",
        "summary_vi": "Hóa đơn, hoàn tiền, ngân sách, kiểm toán, thuế và báo cáo doanh thu.",
    },
    {
        "topic": "HR & Recruitment",
        "title_vi": "Nhân sự, Tuyển dụng & Phúc lợi",
        "summary_vi": "Phỏng vấn, tuyển dụng, lương thưởng, đào tạo, đánh giá năng lực và thăng chức.",
    },
    {
        "topic": "Logistics & Supply Chain",
        "title_vi": "Kho vận, Giao hàng & Chuỗi cung ứng",
        "summary_vi": "Tồn kho, vận chuyển, nhà cung cấp, mua hàng (procurement) và theo dõi đơn hàng.",
    },
    {
        "topic": "Marketing & Sales",
        "title_vi": "Marketing, Thương hiệu & Bán hàng",
        "summary_vi": "Chiến dịch quảng bá, khảo sát thị trường, ra mắt sản phẩm và chốt doanh số.",
    },
    {
        "topic": "Travel & Hospitality",
        "title_vi": "Công tác, Sân bay, Khách sạn & Sự kiện",
        "summary_vi": "Đặt vé, làm thủ tục bay, phòng khách sạn, hội nghị và nhà hàng.",
    },
    {
        "topic": "Contracts & Legal",
        "title_vi": "Hợp đồng, Pháp lý & Tuân thủ",
        "summary_vi": "Điều khoản hợp đồng, gia hạn, bảo hành, sở hữu trí tuệ và quy định an toàn.",
    },
    {
        "topic": "Customer Service & Retail",
        "title_vi": "Chăm sóc Khách hàng & Bán lẻ",
        "summary_vi": "Xử lý khiếu nại, đổi trả, hỗ trợ kỹ thuật, cửa hàng và trải nghiệm khách hàng.",
    },
    {
        "topic": "Management & Strategy",
        "title_vi": "Quản trị, Lãnh đạo & Chiến lược",
        "summary_vi": "Hoạch định chiến lược, quản trị rủi ro, sáp nhập, thuyết trình và điều hành.",
    },
    {
        "topic": "Operations & Quality",
        "title_vi": "Vận hành, Sản xuất & Kiểm soát chất lượng",
        "summary_vi": "Dây chuyền sản xuất, kiểm định chất lượng, bảo trì cơ sở vật chất và năng lượng.",
    },
    {
        "topic": "Academic & High-Score 750+",
        "title_vi": "Collocation & Từ vựng B2–C1 (750–850+)",
        "summary_vi": "Cụm từ ăn điểm cao cho Part 6–7, Speaking Q11 và Writing Q6–8.",
    },
]

_TOPIC_MAP: dict[str, str] = {
    # 1. Office & Meetings
    "Office": "Office & Meetings",
    "Workplace": "Office & Meetings",
    "Meetings": "Office & Meetings",
    "Reports": "Office & Meetings",
    "Business Email": "Office & Meetings",
    "Email Writing": "Office & Meetings",
    "Facilities": "Office & Meetings",
    "Saved from Exam": "Office & Meetings",
    # 2. IT, Tech & Digital
    "Technology": "IT, Tech & Digital",
    "IT": "IT, Tech & Digital",
    "IT & Cloud": "IT, Tech & Digital",
    "IT Support": "IT, Tech & Digital",
    "IT & Essay": "IT, Tech & Digital",
    "Tech": "IT, Tech & Digital",
    "Tech & Essay": "IT, Tech & Digital",
    "Tech Writing": "IT, Tech & Digital",
    "Tech & Travel": "IT, Tech & Digital",
    "Enterprise Tech": "IT, Tech & Digital",
    "Digital Workplace": "IT, Tech & Digital",
    "Cybersecurity": "IT, Tech & Digital",
    "Security": "IT, Tech & Digital",
    "SaaS": "IT, Tech & Digital",
    "Engineering": "IT, Tech & Digital",
    "R&D": "IT, Tech & Digital",
    # 3. Finance & Accounting
    "Finance": "Finance & Accounting",
    "Corporate Finance": "Finance & Accounting",
    "Accounting": "Finance & Accounting",
    "Auditing": "Finance & Accounting",
    "Billing": "Finance & Accounting",
    "Economy": "Finance & Accounting",
    "Economics": "Finance & Accounting",
    "Insurance": "Finance & Accounting",
    "Real Estate": "Finance & Accounting",
    # 4. HR & Recruitment
    "HR": "HR & Recruitment",
    "HR & Operations": "HR & Recruitment",
    "HR & Legal": "HR & Recruitment",
    "HR & Essay": "HR & Recruitment",
    "Recruitment": "HR & Recruitment",
    "Training": "HR & Recruitment",
    "Benefits": "HR & Recruitment",
    "Compensation": "HR & Recruitment",
    "Payroll & Benefits": "HR & Recruitment",
    "Career": "HR & Recruitment",
    "Skills": "HR & Recruitment",
    "Motivation": "HR & Recruitment",
    "Culture": "HR & Recruitment",
    # 5. Logistics & Supply Chain
    "Logistics": "Logistics & Supply Chain",
    "Supply Chain": "Logistics & Supply Chain",
    "Warehouse": "Logistics & Supply Chain",
    "Inventory": "Logistics & Supply Chain",
    "Procurement": "Logistics & Supply Chain",
    "Purchasing": "Logistics & Supply Chain",
    "Sourcing": "Logistics & Supply Chain",
    "Trade": "Logistics & Supply Chain",
    "Transit": "Logistics & Supply Chain",
    # 6. Marketing & Sales
    "Marketing": "Marketing & Sales",
    "Sales": "Marketing & Sales",
    "Advertising": "Marketing & Sales",
    "Branding": "Marketing & Sales",
    "Media": "Marketing & Sales",
    "PR": "Marketing & Sales",
    "Business Deals": "Marketing & Sales",
    # 7. Travel & Hospitality
    "Travel": "Travel & Hospitality",
    "Hospitality": "Travel & Hospitality",
    "Tourism": "Travel & Hospitality",
    "Events": "Travel & Hospitality",
    "Conferences": "Travel & Hospitality",
    "Traffic": "Travel & Hospitality",
    # 8. Contracts & Legal
    "Contracts": "Contracts & Legal",
    "Legal": "Contracts & Legal",
    "Compliance": "Contracts & Legal",
    "Policy": "Contracts & Legal",
    "IP & Law": "Contracts & Legal",
    "Warranty": "Contracts & Legal",
    # 9. Customer Service & Retail
    "Customer Service": "Customer Service & Retail",
    "Customer Support": "Customer Service & Retail",
    "Support": "Customer Service & Retail",
    "Retail": "Customer Service & Retail",
    # 10. Management & Strategy
    "Management": "Management & Strategy",
    "Executive Management": "Management & Strategy",
    "Leadership": "Management & Strategy",
    "Strategy": "Management & Strategy",
    "Risk": "Management & Strategy",
    "Risk Management": "Management & Strategy",
    "Risk & Writing": "Management & Strategy",
    "Corporate": "Management & Strategy",
    "Business": "Management & Strategy",
    "Presentation": "Management & Strategy",
    # 11. Operations & Quality
    "Operations": "Operations & Quality",
    "Quality": "Operations & Quality",
    "Quality Control": "Operations & Quality",
    "Manufacturing": "Operations & Quality",
    "Materials": "Operations & Quality",
    "Safety": "Operations & Quality",
    "Energy": "Operations & Quality",
    "ESG": "Operations & Quality",
    "Sustainability": "Operations & Quality",
    # 12. Academic & High-Score 750+
    "TOEIC 750-850+": "Academic & High-Score 750+",
    "Business Collocations": "Academic & High-Score 750+",
    "Essay Writing": "Academic & High-Score 750+",
    "Essay & Email": "Academic & High-Score 750+",
    "Writing": "Academic & High-Score 750+",
    "Writing Q8": "Academic & High-Score 750+",
    "Speaking": "Academic & High-Score 750+",
    "Speaking & Writing": "Academic & High-Score 750+",
    "Speaking Q10": "Academic & High-Score 750+",
    "Speaking Q11": "Academic & High-Score 750+",
    "Grammar Q": "Academic & High-Score 750+",
}


def _tts(text: str, voice: str = "US_F") -> str:
    return f"/api/audio/tts?text={quote(text[:460])}&voice={voice}"


# +18 bài Speaking & Shadowing mới (nâng từ 17 -> 35 bài chia theo Chủ đề rõ ràng)
EXTRA_SPEAKING_PROMPTS: list[dict] = [
    # --- 6 bài Shadowing thực chiến mới (IT, Đời sống, Công sở) ---
    {
        "id": "spk_shadow_07_it_standup",
        "task_type": "shadowing",
        "question_range": "Shadowing · IT",
        "title": "Shadowing 7 (IT): Báo cáo Daily Standup & Blocker gọn gàng",
        "prompt_text": "Yesterday I wrapped up the payment webhook integration and added unit tests. Today I am moving on to the dashboard caching layer, and I am currently blocked on the staging API key from DevOps.",
        "info_card": {"category": "IT & Tech"},
        "image_url": "",
        "prep_seconds": 15,
        "speak_seconds": 30,
        "sample_answer": "Yesterday I wrapped up the payment webhook integration and added unit tests. Today I am moving on to the dashboard caching layer, and I am currently blocked on the staging API key from DevOps.",
        "sample_audio_url": _tts("Yesterday I wrapped up the payment webhook integration and added unit tests. Today I am moving on to the dashboard caching layer, and I am currently blocked on the staging API key from DevOps.", "US_M"),
        "key_phrases": ["wrapped up", "moving on to", "blocked on", "staging API key"],
        "grammar_notes_vi": "Chủ đề IT Standup: Nhấn trọng âm vào động từ hành động (wrapped UP, MOVING on, BLOCKED on) và ngắt nhịp rõ sau mỗi mốc thời gian Yesterday / Today.",
    },
    {
        "id": "spk_shadow_08_it_incident",
        "task_type": "shadowing",
        "question_range": "Shadowing · IT",
        "title": "Shadowing 8 (IT): Xử lý sự cố Production & Rollback bình tĩnh",
        "prompt_text": "We detected a spike in five-hundred errors right after the latest release. I have already rolled back the deployment to stabilize traffic, and now I am checking the database logs to isolate the root cause.",
        "info_card": {"category": "IT & Tech"},
        "image_url": "",
        "prep_seconds": 15,
        "speak_seconds": 30,
        "sample_answer": "We detected a spike in five-hundred errors right after the latest release. I have already rolled back the deployment to stabilize traffic, and now I am checking the database logs to isolate the root cause.",
        "sample_audio_url": _tts("We detected a spike in five-hundred errors right after the latest release. I have already rolled back the deployment to stabilize traffic, and now I am checking the database logs to isolate the root cause.", "US_F"),
        "key_phrases": ["detected a spike", "rolled back", "stabilize traffic", "root cause"],
        "grammar_notes_vi": "Chủ đề IT Incident: Nối âm 'rolled_back', 'stabilize_traffic'. Giữ giọng bình tĩnh, đều nhịp — xuống giọng ở cuối câu để tạo cảm giác kiểm soát tốt.",
    },
    {
        "id": "spk_shadow_09_it_interview",
        "task_type": "shadowing",
        "question_range": "Shadowing · IT",
        "title": "Shadowing 9 (IT): Giới thiệu bản thân & Dự án nổi bật khi phỏng vấn",
        "prompt_text": "I have four years of experience building scalable web applications with React and Python. In my recent project, I redesigned the checkout flow and cut page load time by nearly forty percent.",
        "info_card": {"category": "IT & Tech"},
        "image_url": "",
        "prep_seconds": 15,
        "speak_seconds": 30,
        "sample_answer": "I have four years of experience building scalable web applications with React and Python. In my recent project, I redesigned the checkout flow and cut page load time by nearly forty percent.",
        "sample_audio_url": _tts("I have four years of experience building scalable web applications with React and Python. In my recent project, I redesigned the checkout flow and cut page load time by nearly forty percent.", "UK_M"),
        "key_phrases": ["scalable web applications", "redesigned", "cut page load time", "forty percent"],
        "grammar_notes_vi": "Chủ đề Phỏng vấn IT: Nhấn mạnh con số thành tích ('FOUR years', 'FORTY percent') và bật rõ âm đuôi '-ed' ở 'redesigned' (/d/).",
    },
    {
        "id": "spk_shadow_10_life_travel",
        "task_type": "shadowing",
        "question_range": "Shadowing · Đời sống",
        "title": "Shadowing 10 (Cuộc sống): Sân bay, đổi chỗ ngồi & nhận phòng khách sạn",
        "prompt_text": "Excuse me, could I switch to a window seat if one is still available? Also, my flight arrives quite late tonight, so I would like to confirm that late check-in is arranged under my reservation.",
        "info_card": {"category": "Cuộc sống"},
        "image_url": "",
        "prep_seconds": 15,
        "speak_seconds": 30,
        "sample_answer": "Excuse me, could I switch to a window seat if one is still available? Also, my flight arrives quite late tonight, so I would like to confirm that late check-in is arranged under my reservation.",
        "sample_audio_url": _tts("Excuse me, could I switch to a window seat if one is still available? Also, my flight arrives quite late tonight, so I would like to confirm that late check-in is arranged under my reservation.", "US_F"),
        "key_phrases": ["switch to a window seat", "still available", "late check-in", "reservation"],
        "grammar_notes_vi": "Chủ đề Du lịch & Khách sạn: Câu hỏi Yes/No 'could I switch...' lên giọng nhẹ ở cuối 'available?' để thể hiện sự lịch sự tự nhiên.",
    },
    {
        "id": "spk_shadow_11_life_cafe",
        "task_type": "shadowing",
        "question_range": "Shadowing · Đời sống",
        "title": "Shadowing 11 (Cuộc sống): Đặt món, hỏi gợi ý & thanh toán tự nhiên",
        "prompt_text": "Could I get an iced oat latte with less sugar, please? By the way, do you have any vegetarian lunch options today, and can we split the bill by card when we are done?",
        "info_card": {"category": "Cuộc sống"},
        "image_url": "",
        "prep_seconds": 15,
        "speak_seconds": 30,
        "sample_answer": "Could I get an iced oat latte with less sugar, please? By the way, do you have any vegetarian lunch options today, and can we split the bill by card when we are done?",
        "sample_audio_url": _tts("Could I get an iced oat latte with less sugar, please? By the way, do you have any vegetarian lunch options today, and can we split the bill by card when we are done?", "AU_F"),
        "key_phrases": ["Could I get", "with less sugar", "vegetarian", "split the bill"],
        "grammar_notes_vi": "Chủ đề Quán ăn / Café: Luyện cụm nói nhanh tự nhiên 'Could_I get_an iced_oat latte' và 'split_the bill'.",
    },
    {
        "id": "spk_shadow_12_biz_presentation",
        "task_type": "shadowing",
        "question_range": "Shadowing · Công sở",
        "title": "Shadowing 12 (Công sở): Trình bày số liệu & Chốt hành động tiếp theo",
        "prompt_text": "As you can see on the chart, customer retention climbed steadily throughout the third quarter. To keep this momentum going, I recommend launching the onboarding tutorial by early next month.",
        "info_card": {"category": "Công sở"},
        "image_url": "",
        "prep_seconds": 15,
        "speak_seconds": 30,
        "sample_answer": "As you can see on the chart, customer retention climbed steadily throughout the third quarter. To keep this momentum going, I recommend launching the onboarding tutorial by early next month.",
        "sample_audio_url": _tts("As you can see on the chart, customer retention climbed steadily throughout the third quarter. To keep this momentum going, I recommend launching the onboarding tutorial by early next month.", "UK_F"),
        "key_phrases": ["As you can see", "climbed steadily", "keep this momentum going", "recommend launching"],
        "grammar_notes_vi": "Chủ đề Thuyết trình: Nghỉ 0.4 giây sau mệnh đề dẫn 'As you can see on the chart,' và 'To keep this momentum going,' để giọng nghe cực kỳ chuyên nghiệp.",
    },
    # --- 12 đề TOEIC Speaking Q1-11 Bộ #2 (Đa dạng chủ đề IT, Văn phòng, Du lịch, AI) ---
    {
        "id": "spk_set2_q1_read_aloud",
        "task_type": "read_aloud",
        "question_range": "Q1 · Bộ 2 (IT)",
        "title": "Q1 (Bộ 2 · IT): Thông báo bảo trì hệ thống máy chủ cuối tuần",
        "prompt_text": "Attention all staff members. Our IT department will perform a scheduled server upgrade this Saturday from ten P.M. until two A.M. During this maintenance window, internal email and cloud storage will be temporarily unavailable. Please save all documents before leaving the office on Friday.",
        "info_card": {"category": "IT & Văn phòng"},
        "image_url": "",
        "prep_seconds": 45,
        "speak_seconds": 45,
        "sample_answer": "Attention all staff members. Our IT department will perform a scheduled server upgrade this Saturday from ten P.M. until two A.M. During this maintenance window, internal email and cloud storage will be temporarily unavailable. Please save all documents before leaving the office on Friday.",
        "sample_audio_url": _tts("Attention all staff members. Our IT department will perform a scheduled server upgrade this Saturday from ten P.M. until two A.M. During this maintenance window, internal email and cloud storage will be temporarily unavailable. Please save all documents before leaving the office on Friday.", "US_M"),
        "key_phrases": ["scheduled server upgrade", "maintenance window", "temporarily unavailable"],
        "grammar_notes_vi": "Khung Q1–2: Đọc tách cụm theo dấu phẩy/chấm, nhấn giờ 'TEN P.M. until TWO A.M.' và phát âm rõ 'scheduled' (/ˈskedʒ.uːld/), 'maintenance' (/ˈmeɪn.tən.əns/).",
    },
    {
        "id": "spk_set2_q2_read_aloud",
        "task_type": "read_aloud",
        "question_range": "Q2 · Bộ 2 (Sự kiện)",
        "title": "Q2 (Bộ 2 · Sự kiện): Lời chào mở màn Hội thảo Công nghệ 2026",
        "prompt_text": "Welcome to the Annual Digital Innovation Summit at Riverside Convention Center. Registration badges can be picked up at the main lobby desk. Morning workshops begin promptly at nine o'clock, followed by a networking lunch in the Grand Hall. We hope you enjoy an inspiring day of sessions.",
        "info_card": {"category": "Sự kiện & Hội thảo"},
        "image_url": "",
        "prep_seconds": 45,
        "speak_seconds": 45,
        "sample_answer": "Welcome to the Annual Digital Innovation Summit at Riverside Convention Center. Registration badges can be picked up at the main lobby desk. Morning workshops begin promptly at nine o'clock, followed by a networking lunch in the Grand Hall. We hope you enjoy an inspiring day of sessions.",
        "sample_audio_url": _tts("Welcome to the Annual Digital Innovation Summit at Riverside Convention Center. Registration badges can be picked up at the main lobby desk. Morning workshops begin promptly at nine o'clock, followed by a networking lunch in the Grand Hall. We hope you enjoy an inspiring day of sessions.", "UK_F"),
        "key_phrases": ["Annual Digital Innovation Summit", "picked up", "promptly at nine"],
        "grammar_notes_vi": "Khung Q1–2: Lên giọng thân thiện ở câu chào 'Welcome to...', nhấn rõ danh từ riêng và bật âm cuối /s/ ở 'badges', 'workshops', 'sessions'.",
    },
    {
        "id": "spk_set2_q3_describe_pic",
        "task_type": "describe_picture",
        "question_range": "Q3 · Bộ 2 (Café)",
        "title": "Q3 (Bộ 2 · Đời sống): Mô tả ảnh Quán cà phê làm việc từ xa",
        "prompt_text": "Describe the picture in as much detail as you can. Mention the setting, the people, their actions, and objects in the background.",
        "info_card": {"category": "Đời sống & Làm việc từ xa"},
        "image_url": "/media/images/p1_cafe_remote.svg",
        "prep_seconds": 45,
        "speak_seconds": 30,
        "sample_answer": "This picture shows a bright, cozy coffee shop where a young professional is working remotely. In the foreground, a woman is sitting at a wooden table, typing on her laptop with a cup of coffee beside her. Behind her, there is a counter with a barista preparing drinks and a menu board hanging on the wall. Overall, the atmosphere looks calm and productive.",
        "sample_audio_url": _tts("This picture shows a bright, cozy coffee shop where a young professional is working remotely. In the foreground, a woman is sitting at a wooden table, typing on her laptop with a cup of coffee beside her. Behind her, there is a counter with a barista preparing drinks and a menu board hanging on the wall. Overall, the atmosphere looks calm and productive.", "US_F"),
        "key_phrases": ["This picture shows", "In the foreground", "typing on her laptop", "Behind her", "Overall"],
        "grammar_notes_vi": "Khung 4 bước Q3–4: (1) Tổng quan bối cảnh -> (2) Nhân vật chính & hành động (hiện tại tiếp diễn) -> (3) Hậu cảnh (Behind/In the background) -> (4) Cảm nhận chung (Overall, the atmosphere looks...).",
    },
    {
        "id": "spk_set2_q4_describe_pic",
        "task_type": "describe_picture",
        "question_range": "Q4 · Bộ 2 (Kho vận)",
        "title": "Q4 (Bộ 2 · Công việc): Mô tả ảnh Nhân viên kiểm kê kho hàng",
        "prompt_text": "Describe this workplace scene clearly: location, workers, what they are holding or checking, and the surrounding shelves.",
        "info_card": {"category": "Kho vận & Vận hành"},
        "image_url": "/media/images/p1_warehouse_check.svg",
        "prep_seconds": 45,
        "speak_seconds": 30,
        "sample_answer": "This is a photograph taken inside a busy logistics warehouse. In the center, two workers wearing safety vests are checking cardboard boxes stacked on pallets. One of them is holding a clipboard to record inventory numbers, while the other is inspecting a shipping label. In the background, tall metal shelves are neatly filled with packaged goods.",
        "sample_audio_url": _tts("This is a photograph taken inside a busy logistics warehouse. In the center, two workers wearing safety vests are checking cardboard boxes stacked on pallets. One of them is holding a clipboard to record inventory numbers, while the other is inspecting a shipping label. In the background, tall metal shelves are neatly filled with packaged goods.", "US_M"),
        "key_phrases": ["logistics warehouse", "In the center", "wearing safety vests", "holding a clipboard", "In the background"],
        "grammar_notes_vi": "Khung Q3–4: Dùng 'One of them is..., while the other is...' để mô tả 2 người song song cực tự nhiên và ăn điểm ngữ pháp cao.",
    },
    {
        "id": "spk_set2_q5_respond",
        "task_type": "respond_questions",
        "question_range": "Q5 · Bộ 2 (Công việc)",
        "title": "Q5 (Bộ 2 · Đời sống & IT): Bạn dùng điện thoại/máy tính bao lâu mỗi ngày?",
        "prompt_text": "Imagine a technology magazine is conducting a survey. How many hours a day do you spend using a computer or smartphone, and what do you mainly use them for?",
        "info_card": {"category": "Công nghệ & Đời sống"},
        "image_url": "",
        "prep_seconds": 3,
        "speak_seconds": 15,
        "sample_answer": "I spend about eight to nine hours a day on my laptop and phone. I mainly use my laptop for coding, attending online meetings, and writing documentation, while I use my phone for messaging and listening to English podcasts.",
        "sample_audio_url": _tts("I spend about eight to nine hours a day on my laptop and phone. I mainly use my laptop for coding, attending online meetings, and writing documentation, while I use my phone for messaging and listening to English podcasts.", "US_M"),
        "key_phrases": ["spend about", "mainly use", "online meetings", "podcasts"],
        "grammar_notes_vi": "Khung Q5–6 (15 giây): Trả lời trực tiếp câu hỏi trong 1 câu đầu -> Nêu 2 chi tiết ngắn bằng 'while' hoặc 'and'. Không ngập ngừng quá 2 giây.",
    },
    {
        "id": "spk_set2_q6_respond",
        "task_type": "respond_questions",
        "question_range": "Q6 · Bộ 2 (Công việc)",
        "title": "Q6 (Bộ 2 · Đời sống & IT): Bạn thích học qua video hay đọc tài liệu hơn?",
        "prompt_text": "When you need to learn a new technical skill, do you prefer watching video tutorials or reading written documentation? Why?",
        "info_card": {"category": "Công nghệ & Học tập"},
        "image_url": "",
        "prep_seconds": 3,
        "speak_seconds": 15,
        "sample_answer": "I usually prefer reading official documentation first because I can scan for exact examples and copy code quickly. However, if a topic is completely new to me, a short video tutorial helps me grasp the big picture faster.",
        "sample_audio_url": _tts("I usually prefer reading official documentation first because I can scan for exact examples and copy code quickly. However, if a topic is completely new to me, a short video tutorial helps me grasp the big picture faster.", "US_F"),
        "key_phrases": ["prefer reading", "because", "However", "grasp the big picture"],
        "grammar_notes_vi": "Khung Q6 (15 giây): Chọn 1 vế rõ ràng ('I prefer A because...') + 1 câu mở rộng linh hoạt ('However, if...').",
    },
    {
        "id": "spk_set2_q7_respond",
        "task_type": "respond_questions",
        "question_range": "Q7 · Bộ 2 (Công việc)",
        "title": "Q7 (Bộ 2 · Đời sống & IT): Làm sao để hạn chế xao nhãng khi làm việc với thiết bị số?",
        "prompt_text": "What are the most effective ways to stay focused and avoid distractions while working on a computer? Give specific examples.",
        "info_card": {"category": "Năng suất & Công việc"},
        "image_url": "",
        "prep_seconds": 3,
        "speak_seconds": 30,
        "sample_answer": "In my opinion, there are two very effective ways to stay focused. First, turning off non-essential phone notifications and putting chat apps on silent for ninety-minute blocks prevents constant interruptions. Second, keeping a short daily checklist helps me focus on one priority at a time instead of jumping between tabs. These two habits noticeably boost my productivity every day.",
        "sample_audio_url": _tts("In my opinion, there are two very effective ways to stay focused. First, turning off non-essential phone notifications and putting chat apps on silent for ninety-minute blocks prevents constant interruptions. Second, keeping a short daily checklist helps me focus on one priority at a time instead of jumping between tabs. These two habits noticeably boost my productivity every day.", "US_M"),
        "key_phrases": ["two very effective ways", "First", "Second", "boost my productivity"],
        "grammar_notes_vi": "Khung Q7 (30 giây): Mở ý ('There are two effective ways...') -> First + ví dụ cụ thể -> Second + ví dụ cụ thể -> 1 câu chốt kết quả.",
    },
    {
        "id": "spk_set2_q8_info",
        "task_type": "respond_info",
        "question_range": "Q8 · Bộ 2 (IT)",
        "title": "Q8 (Bộ 2 · Lịch Training IT): Hỏi ngày giờ & địa điểm buổi Onboarding",
        "prompt_text": "Hi, I'm a new software engineer joining next week. Could you tell me when the Engineering Onboarding Workshop starts and where it will be held?",
        "info_card": {
            "heading": "Engineering Onboarding Schedule — Tuesday, May 19",
            "location": "Tech Hub Building, Floor 4, Room 402",
            "rows": [
                {"time": "09:00 AM – 10:15 AM", "session": "Company Architecture & Git Workflow (Lead: Minh Tran)"},
                {"time": "10:30 AM – 12:00 PM", "session": "Security & VPN Access Setup — Laptop Required"},
                {"time": "01:30 PM – 03:00 PM", "session": "Live Deployment Sandbox Lab (Cancelled — Moved to Thursday)"},
                {"time": "03:15 PM – 04:30 PM", "session": "Q&A with Engineering Managers & Team Welcome"},
            ],
        },
        "image_url": "",
        "prep_seconds": 3,
        "speak_seconds": 15,
        "sample_answer": "Sure! The Engineering Onboarding Workshop takes place on Tuesday, May nineteenth, starting at nine A.M. It will be held in Room four-oh-two on the fourth floor of the Tech Hub Building.",
        "sample_audio_url": _tts("Sure! The Engineering Onboarding Workshop takes place on Tuesday, May nineteenth, starting at nine A.M. It will be held in Room four-oh-two on the fourth floor of the Tech Hub Building.", "US_F"),
        "key_phrases": ["takes place on", "starting at nine A.M.", "Room four-oh-two", "Tech Hub Building"],
        "grammar_notes_vi": "Khung Q8 (15 giây): Đọc chính xác ngày + giờ + địa điểm từ dòng tiêu đề bảng thông tin, mở đầu lịch sự bằng 'Sure!' hoặc 'Certainly!'.",
    },
    {
        "id": "spk_set2_q9_info",
        "task_type": "respond_info",
        "question_range": "Q9 · Bộ 2 (IT)",
        "title": "Q9 (Bộ 2 · Lịch Training IT): Đính chính buổi Sandbox Lab buổi chiều bị dời lịch",
        "prompt_text": "I'm really looking forward to the Live Deployment Sandbox Lab at 1:30 P.M. That session is still happening on Tuesday afternoon, right?",
        "info_card": {
            "heading": "Engineering Onboarding Schedule — Tuesday, May 19",
            "location": "Tech Hub Building, Floor 4, Room 402",
            "rows": [
                {"time": "09:00 AM – 10:15 AM", "session": "Company Architecture & Git Workflow (Lead: Minh Tran)"},
                {"time": "10:30 AM – 12:00 PM", "session": "Security & VPN Access Setup — Laptop Required"},
                {"time": "01:30 PM – 03:00 PM", "session": "Live Deployment Sandbox Lab (Cancelled — Moved to Thursday)"},
                {"time": "03:15 PM – 04:30 PM", "session": "Q&A with Engineering Managers & Team Welcome"},
            ],
        },
        "image_url": "",
        "prep_seconds": 3,
        "speak_seconds": 15,
        "sample_answer": "Actually, I'm afraid there has been a change. The Live Deployment Sandbox Lab at one-thirty P.M. has been cancelled for Tuesday and moved to Thursday instead.",
        "sample_audio_url": _tts("Actually, I'm afraid there has been a change. The Live Deployment Sandbox Lab at one-thirty P.M. has been cancelled for Tuesday and moved to Thursday instead.", "US_F"),
        "key_phrases": ["Actually", "there has been a change", "cancelled", "moved to Thursday"],
        "grammar_notes_vi": "Khung Q9 (15 giây - Câu đính chính kinh điển): Luôn mở đầu 'Actually, I'm afraid there has been a change...' rồi sửa thông tin sai theo bảng.",
    },
    {
        "id": "spk_set2_q10_info",
        "task_type": "respond_info",
        "question_range": "Q10 · Bộ 2 (IT)",
        "title": "Q10 (Bộ 2 · Lịch Training IT): Tóm tắt toàn bộ các phiên buổi sáng",
        "prompt_text": "Could you give me all the details about the morning sessions? Also, do I need to bring anything special?",
        "info_card": {
            "heading": "Engineering Onboarding Schedule — Tuesday, May 19",
            "location": "Tech Hub Building, Floor 4, Room 402",
            "rows": [
                {"time": "09:00 AM – 10:15 AM", "session": "Company Architecture & Git Workflow (Lead: Minh Tran)"},
                {"time": "10:30 AM – 12:00 PM", "session": "Security & VPN Access Setup — Laptop Required"},
                {"time": "01:30 PM – 03:00 PM", "session": "Live Deployment Sandbox Lab (Cancelled — Moved to Thursday)"},
                {"time": "03:15 PM – 04:30 PM", "session": "Q&A with Engineering Managers & Team Welcome"},
            ],
        },
        "image_url": "",
        "prep_seconds": 3,
        "speak_seconds": 30,
        "sample_answer": "Of course! There are two sessions scheduled in the morning. First, from nine to ten-fifteen A.M., Minh Tran will lead a session on Company Architecture and Git Workflow. Second, from ten-thirty A.M. to noon, there is a Security and VPN Access Setup workshop, and please note that your laptop is required for that session.",
        "sample_audio_url": _tts("Of course! There are two sessions scheduled in the morning. First, from nine to ten-fifteen A.M., Minh Tran will lead a session on Company Architecture and Git Workflow. Second, from ten-thirty A.M. to noon, there is a Security and VPN Access Setup workshop, and please note that your laptop is required for that session.", "US_F"),
        "key_phrases": ["There are two sessions", "First", "Second", "laptop is required"],
        "grammar_notes_vi": "Khung Q10 (30 giây): Đếm tổng số mục ('There are two sessions...') -> Nêu lần lượt giờ + tên phiên + người dẫn/lưu ý quan trọng ('laptop is required').",
    },
    {
        "id": "spk_set2_q11_opinion_ai",
        "task_type": "express_opinion",
        "question_range": "Q11 · Bộ 2 (IT & AI)",
        "title": "Q11 (Bộ 2 · Công nghệ): Công ty có nên khuyến khích nhân viên dùng công cụ AI hàng ngày?",
        "prompt_text": "Some companies encourage employees to use AI tools in their daily work, while others restrict them due to privacy concerns. Which approach do you agree with? Give specific reasons and examples to support your opinion.",
        "info_card": {"category": "IT, AI & Công sở"},
        "image_url": "",
        "prep_seconds": 45,
        "speak_seconds": 60,
        "sample_answer": "I strongly believe that companies should encourage employees to use AI tools responsibly rather than banning them completely. First of all, AI significantly boosts daily productivity by automating repetitive tasks such as drafting emails, summarizing meetings, and writing routine test cases. For example, in my own software team, using AI coding assistants cut debugging time by nearly thirty percent. Second, privacy risks can be safely managed through clear company guidelines and approved enterprise accounts instead of a total ban. Therefore, guided AI adoption gives both employees and businesses a huge competitive advantage.",
        "sample_audio_url": _tts("I strongly believe that companies should encourage employees to use AI tools responsibly rather than banning them completely. First of all, AI significantly boosts daily productivity by automating repetitive tasks such as drafting emails, summarizing meetings, and writing routine test cases. For example, in my own software team, using AI coding assistants cut debugging time by nearly thirty percent. Second, privacy risks can be safely managed through clear company guidelines and approved enterprise accounts instead of a total ban. Therefore, guided AI adoption gives both employees and businesses a huge competitive advantage.", "US_M"),
        "key_phrases": ["strongly believe", "First of all", "For example", "Second", "Therefore"],
        "grammar_notes_vi": "Khung O-R-E-O 60 giây cho Q11 (Band 160–200): Opinion (Nêu lập trường rõ) -> Reason 1 + Example thực tế -> Reason 2 -> Opinion Conclusion ('Therefore,...').",
    },
    {
        "id": "spk_set2_q11_opinion_life",
        "task_type": "express_opinion",
        "question_range": "Q11 · Bộ 2 (Đời sống)",
        "title": "Q11 (Bộ 2 · Đời sống): Nên làm việc ở công ty lớn ổn định hay startup linh hoạt?",
        "prompt_text": "Do you think it is better for young professionals to start their career at a large established company or a small fast-growing startup? Explain your preference with reasons and examples.",
        "info_card": {"category": "Sự nghiệp & Đời sống"},
        "image_url": "",
        "prep_seconds": 45,
        "speak_seconds": 60,
        "sample_answer": "In my view, starting a career at a small fast-growing startup offers more valuable learning opportunities for young professionals. First, employees at startups usually take ownership of end-to-end features rather than doing just one narrow task. For instance, a junior developer often works directly with product designers and customers, which builds both technical and communication skills rapidly. Second, startups provide faster feedback and closer mentorship from senior founders. Although large corporations offer more structured training, the hands-on experience at a startup helps young talent grow much faster.",
        "sample_audio_url": _tts("In my view, starting a career at a small fast-growing startup offers more valuable learning opportunities for young professionals. First, employees at startups usually take ownership of end-to-end features rather than doing just one narrow task. For instance, a junior developer often works directly with product designers and customers, which builds both technical and communication skills rapidly. Second, startups provide faster feedback and closer mentorship from senior founders. Although large corporations offer more structured training, the hands-on experience at a startup helps young talent grow much faster.", "UK_M"),
        "key_phrases": ["In my view", "First", "For instance", "Second", "Although"],
        "grammar_notes_vi": "Khung Q11: Thêm mệnh đề nhượng bộ 'Although large corporations offer..., ...' ở câu kết giúp điểm ngữ pháp & lập luận đạt ngưỡng 5/5!",
    },
]

# +9 đề Writing mới (nâng từ 15 -> 24 đề chia theo chủ đề thực tế IT, Công sở, Khách hàng, Đời sống)
EXTRA_WRITING_PROMPTS: list[dict] = [
    {
        "id": "wrt_p1_q09",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q9 · Lập trình viên & Hai màn hình",
        "prompt_text": "Viết MỘT câu hoàn chỉnh mô tả bức ảnh, bắt buộc sử dụng đủ 2 từ khóa cho sẵn (đúng thì và cấu trúc).",
        "keywords": ["review", "screen"],
        "image_url": "/media/images/p1_office_laptop.svg",
        "email_context": {},
        "prep_seconds": 0,
        "write_seconds": 120,
        "min_words": 10,
        "sample_answer": "A software engineer is carefully reviewing system metrics on a bright computer screen at his desk.",
        "scoring_criteria_vi": "Đạt 3/3 khi dùng đủ 2 từ khóa (cho phép chia thì/số nhiều), đúng ngữ pháp, câu có chi tiết bối cảnh rõ ràng.",
        "key_phrases": ["is reviewing", "on a computer screen", "at his desk"],
        "difficulty": "650+",
    },
    {
        "id": "wrt_p1_q10",
        "part": 1,
        "question_range": "Q1–Q5",
        "title": "Q10 · Cuộc họp trực tuyến & Ghi chú",
        "prompt_text": "Viết MỘT câu hoàn chỉnh mô tả cảnh họp nhóm, sử dụng chính xác cả 2 từ khóa cho sẵn.",
        "keywords": ["discuss", "schedule"],
        "image_url": "/media/images/p1_team_meeting.svg",
        "email_context": {},
        "prep_seconds": 0,
        "write_seconds": 120,
        "min_words": 10,
        "sample_answer": "Several colleagues are gathered around the conference table to discuss the upcoming project schedule together.",
        "scoring_criteria_vi": "Dùng cấu trúc 'be gathered ... to discuss ...' hoặc 'are discussing ...' kết hợp trạng từ/cụm giới từ chỉ nơi chốn.",
        "key_phrases": ["gathered around", "to discuss", "project schedule"],
        "difficulty": "700+",
    },
    {
        "id": "wrt_p2_q05_it_bug",
        "part": 2,
        "question_range": "Q6–Q7",
        "title": "Q6 · Email báo lỗi đăng nhập cho Khách hàng & Hẹn bản vá (IT)",
        "prompt_text": "Phản hồi email khiếu nại của khách hàng doanh nghiệp. Bắt buộc: (1) Xin lỗi sự cố, (2) Giải thích ngắn nguyên nhân & cách khắc phục tạm thời, (3) Xác nhận mốc thời gian tung bản vá chính thức.",
        "keywords": ["apologize", "workaround", "patch"],
        "image_url": "",
        "email_context": {
            "from": "David Miller <david.miller@apexclient.com>",
            "subject": "Urgent: Team unable to log in to Analytics Portal",
            "body": "Hello Support Team,\n\nSince 9:00 AM today, several of our managers have received an authentication error whenever they try to log in to the Analytics Portal. We have a board presentation tomorrow morning. Please let us know what caused this issue and when it will be resolved.\n\nBest regards,\nDavid Miller",
        },
        "prep_seconds": 0,
        "write_seconds": 600,
        "min_words": 75,
        "sample_answer": "Dear Mr. Miller,\n\nThank you for alerting us immediately, and please accept our sincere apologies for the inconvenience caused to your team.\n\nOur engineering team identified that an expired session token configuration triggered the login error after this morning's routine update. As an immediate workaround, please ask affected managers to clear their browser cache or sign in using an incognito window, which bypasses the cached token.\n\nWe are currently testing a permanent patch and expect to deploy it by 5:00 PM today, well ahead of your board presentation tomorrow. I will send you a confirmation email as soon as the fix is live.\n\nBest regards,\nTechnical Support Lead",
        "scoring_criteria_vi": "Đạt 5/5 khi mở/kết email chuẩn mực, đáp ứng đủ 3 yêu cầu, giọng điệu bình tĩnh chuyên nghiệp và dùng từ vựng IT tự nhiên.",
        "key_phrases": ["sincere apologies", "identified that", "As an immediate workaround", "permanent patch"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_p2_q06_hr_interview",
        "part": 2,
        "question_range": "Q6–Q7",
        "title": "Q6 · Email xác nhận lịch phỏng vấn & Đề xuất đổi khung giờ",
        "prompt_text": "Trả lời email mời phỏng vấn của bộ phận Nhân sự. Yêu cầu: (1) Cảm ơn lời mời, (2) Đề xuất khéo léo đổi sang khung giờ khác vì trùng lịch công tác, (3) Hỏi 1 câu về thành phần hội đồng hoặc hình thức bài test kỹ thuật.",
        "keywords": ["appreciate", "reschedule", "interview"],
        "image_url": "",
        "email_context": {
            "from": "Hannah Park <hannah.park@nexustech.io>",
            "subject": "Interview Invitation — Senior Fullstack Developer",
            "body": "Dear Candidate,\n\nWe were impressed by your application and would like to invite you to a 60-minute technical interview this Wednesday at 2:00 PM via Zoom. Please reply to confirm your availability.\n\nWarm regards,\nHannah Park, Talent Acquisition",
        },
        "prep_seconds": 0,
        "write_seconds": 600,
        "min_words": 75,
        "sample_answer": "Dear Ms. Park,\n\nThank you very much for considering my application. I truly appreciate the opportunity to interview for the Senior Fullstack Developer position at NexusTech.\n\nUnfortunately, I have a mandatory client deployment scheduled this Wednesday at 2:00 PM. Would it be possible to reschedule our interview to Thursday morning at 10:00 AM or Friday afternoon at 3:00 PM? I am happy to adjust to whichever slot works best for your team.\n\nAlso, could you please let me know whether the session will include a live coding exercise so I can prepare accordingly?\n\nBest regards,\nMinh Hoang",
        "scoring_criteria_vi": "Đạt 5/5 khi từ chối/đổi lịch cực lịch sự ('Would it be possible to reschedule...'), đưa sẵn 2 khung giờ thay thế và hỏi câu hỏi liên quan.",
        "key_phrases": ["truly appreciate", "Would it be possible to reschedule", "works best for your team", "prepare accordingly"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_p2_q07_vendor_quote",
        "part": 2,
        "question_range": "Q6–Q7",
        "title": "Q7 · Email yêu cầu báo giá & Đàm phán chiết khấu thiết bị văn phòng",
        "prompt_text": "Viết email gửi nhà cung cấp hỏi báo giá mua 25 màn hình máy tính cho văn phòng mới. Yêu cầu: (1) Nêu số lượng và thời gian cần giao, (2) Hỏi chính sách chiết khấu số lượng lớn & bảo hành, (3) Đề nghị gửi báo giá trước Thứ Sáu.",
        "keywords": ["quotation", "discount", "warranty"],
        "image_url": "",
        "email_context": {
            "from": "Sales Department <sales@prodisplay.com>",
            "subject": "Corporate Hardware Catalog 2026",
            "body": "Hello,\n\nThank you for visiting our website. We supply ergonomic monitors and docking stations for corporate offices across the region. Let us know your requirements and our team will prepare a customized proposal.\n\nSincerely,\nProDisplay Corporate Sales",
        },
        "prep_seconds": 0,
        "write_seconds": 600,
        "min_words": 75,
        "sample_answer": "Dear ProDisplay Sales Team,\n\nWe are opening a new engineering office next month and would like to request a formal quotation for twenty-five 27-inch ergonomic monitors and matching USB-C docking stations.\n\nIdeally, we need the equipment delivered and installed by the fifteenth of next month. Could you please clarify whether you offer a bulk purchase discount for orders of this size, as well as the standard warranty coverage and on-site replacement terms?\n\nIf possible, please send us the itemized quotation by this Friday so our finance department can review and approve the purchase order promptly.\n\nBest regards,\nOperations Manager",
        "scoring_criteria_vi": "Rõ ràng số lượng, mốc giao hàng, yêu cầu báo giá chi tiết ('itemized quotation') và điều kiện bảo hành.",
        "key_phrases": ["formal quotation", "bulk purchase discount", "warranty coverage", "itemized quotation"],
        "difficulty": "750+",
    },
    {
        "id": "wrt_p3_q04_lifelong_learning",
        "part": 3,
        "question_range": "Q8",
        "title": "Q8 · Luận: Kỹ năng mềm (Giao tiếp) vs Kỹ năng chuyên môn kỹ thuật — Cái nào quan trọng hơn?",
        "prompt_text": "Do you agree or disagree with the following statement? 'In today's workplace, strong communication skills are just as important as technical expertise for career advancement.' Write an essay of 250–300 words with specific reasons and examples.",
        "keywords": ["communication", "technical", "advancement", "collaboration"],
        "image_url": "",
        "prep_seconds": 0,
        "write_seconds": 1800,
        "min_words": 200,
        "sample_answer": "In the modern workplace, technical expertise alone is rarely enough to reach senior positions. I strongly agree that strong communication skills are just as important as technical knowledge for long-term career advancement.\n\nFirst, complex projects today require close collaboration across multiple departments. Even the most brilliant software engineer or financial analyst cannot create full business value if they cannot clearly explain requirements, risks, and trade-offs to non-technical stakeholders. For instance, when a developer presents a clear timeline and explains why a database upgrade is necessary, managers can approve resources much faster and prevent costly misunderstandings.\n\nSecond, career advancement inevitably involves mentoring junior colleagues and leading teams. Leadership relies heavily on active listening, constructive feedback, and persuasive writing. While technical skills help employees deliver individual tasks accurately, communication skills multiply the impact of an entire team. In fact, many technology companies promote engineers to tech lead roles precisely because they bridge the gap between product goals and engineering execution.\n\nAdmittedly, without solid technical competence, communication alone cannot solve real operational problems. However, both skill sets reinforce each other. Technical expertise opens the door to an industry, whereas clear communication unlocks leadership opportunities.\n\nIn conclusion, professionals who invest equally in technical mastery and clear communication are far better positioned to succeed and advance in today's collaborative economy.",
        "scoring_criteria_vi": "Đủ 4–5 đoạn mạch lạc (Mở bài nêu lập trường -> Thân bài 1 + Ví dụ -> Thân bài 2 -> Đoạn nhượng bộ -> Kết bài), đa dạng từ nối và cấu trúc câu phức.",
        "key_phrases": ["I strongly agree", "For instance", "bridge the gap", "Admittedly", "In conclusion"],
        "difficulty": "800+",
    },
    {
        "id": "wrt_p3_q05_four_day_week",
        "part": 3,
        "question_range": "Q8",
        "title": "Q8 · Luận: Áp dụng tuần làm việc 4 ngày (giữ nguyên lương) có lợi hay hại cho doanh nghiệp?",
        "prompt_text": "Some organizations are experimenting with a four-day workweek without reducing employee pay. Do the advantages of this policy outweigh the disadvantages? Support your opinion with specific reasons and examples.",
        "keywords": ["productivity", "burnout", "four-day", "customers"],
        "image_url": "",
        "prep_seconds": 0,
        "write_seconds": 1800,
        "min_words": 200,
        "sample_answer": "The idea of a four-day workweek without pay cuts has gained significant attention worldwide. Although this model poses scheduling challenges for certain industries, I believe its advantages strongly outweigh the disadvantages for most modern organizations.\n\nTo begin with, a shorter workweek significantly reduces employee burnout and boosts focused productivity. When staff know they have four days instead of five to hit weekly goals, teams naturally eliminate unnecessary meetings and prioritize high-impact work. In several pilot programs across Europe and Asia, companies reported equal or higher output alongside sharp drops in sick leave and staff turnover.\n\nFurthermore, offering a four-day schedule becomes a powerful advantage in attracting and retaining top talent. Skilled professionals increasingly value work-life balance alongside salary. A well-rested workforce returns to the office with fresher ideas, stronger morale, and deeper loyalty to the company, saving organizations substantial recruitment and training costs.\n\nOf course, critics point out that customer-facing teams still need five-day coverage. However, businesses can easily solve this by rotating days off—having half the team off on Mondays and the other half off on Fridays—so clients receive uninterrupted service.\n\nIn summary, when implemented with clear performance metrics and smart rotation, a four-day workweek creates a healthier, more motivated, and more productive organization.",
        "scoring_criteria_vi": "Lập luận 2 chiều sắc nét, có phản biện (critics point out... However...) và giải pháp thực tế (rotating days off).",
        "key_phrases": ["outweigh the disadvantages", "To begin with", "Furthermore", "critics point out", "In summary"],
        "difficulty": "800+",
    },
    {
        "id": "wrt_p3_q06_customer_feedback",
        "part": 3,
        "question_range": "Q8",
        "title": "Q8 · Luận: Giữ chân khách hàng cũ vs Chi tiền quảng cáo tìm khách hàng mới",
        "prompt_text": "Should companies spend more of their marketing budget on retaining existing customers or on advertising to attract new ones? Explain your position with reasons and examples.",
        "keywords": ["retention", "marketing", "loyalty", "advertising"],
        "image_url": "",
        "prep_seconds": 0,
        "write_seconds": 1800,
        "min_words": 200,
        "sample_answer": "Allocating a marketing budget effectively is one of the most critical decisions a business faces. While attracting new buyers is essential for expansion, I believe companies should prioritize retaining existing customers over heavy advertising for new ones.\n\nFirst, customer retention is far more cost-effective than customer acquisition. Advertising costs on digital platforms continue to rise every year, and convincing a first-time buyer to trust an unfamiliar brand requires substantial investment. In contrast, existing customers already understand the company's products, making it much cheaper to encourage repeat purchases or subscription upgrades.\n\nSecond, satisfied long-term customers generate the most trustworthy form of marketing: word-of-mouth referrals. For example, when a software company invests in responsive support and useful feature updates, loyal clients enthusiastically recommend the service to peers and leave positive online reviews. This organic trust converts prospects far more effectively than paid banner ads.\n\nAdmittedly, brand-new startups must allocate initial funds to awareness campaigns to build their first user base. Nevertheless, once a company establishes steady demand, shifting focus toward loyalty programs and product quality delivers much higher long-term profitability.\n\nIn conclusion, prioritizing customer retention lowers marketing costs, strengthens brand reputation, and builds a sustainable engine for organic growth.",
        "scoring_criteria_vi": "Phát triển 2 luận điểm sắc bén (chi phí thấp hơn + hiệu ứng truyền miệng) + đoạn nhượng bộ cho startup mới thành lập.",
        "key_phrases": ["prioritize retaining", "cost-effective", "word-of-mouth referrals", "Admittedly", "sustainable engine"],
        "difficulty": "800+",
    },
    {
        "id": "wrt_p3_q07_data_privacy",
        "part": 3,
        "question_range": "Q8",
        "title": "Q8 · Luận: Cá nhân hóa dịch vụ bằng dữ liệu người dùng vs Quyền riêng tư dữ liệu",
        "prompt_text": "Many digital services collect user data to offer personalized recommendations, yet users increasingly worry about privacy. How should companies balance personalization and data privacy? Write a structured essay.",
        "keywords": ["privacy", "personalized", "transparent", "consent"],
        "image_url": "",
        "prep_seconds": 0,
        "write_seconds": 1800,
        "min_words": 200,
        "sample_answer": "Personalized digital services have made shopping, learning, and entertainment remarkably convenient, yet growing concerns over data breaches have made privacy a top priority. In my opinion, companies can successfully balance personalization and privacy by adopting strict transparency and user-controlled consent.\n\nFirst, organizations should collect only the minimum data strictly necessary to improve user experience. Rather than silently tracking every click across external websites, companies should clearly explain what data is gathered and how it benefits the user. For example, an online learning platform only needs to track quiz accuracy and study time—not personal contacts or location—to recommend useful review lessons.\n\nSecond, businesses must give users simple, one-click control over their privacy settings. When customers can easily opt out of targeted tracking, export their information, or delete their account data at any time, they feel respected rather than exploited. Furthermore, investing in strong encryption and regular security audits protects both customer trust and company reputation.\n\nIn the long run, privacy is not an obstacle to personalization; it is the foundation of customer trust. By combining transparent policies, minimal data collection, and meaningful user control, technology companies can deliver smart services while safeguarding privacy.",
        "scoring_criteria_vi": "Cấu trúc bài luận giải pháp chuẩn ETS 2026: nêu rõ 2 giải pháp trụ cột (thu thập tối thiểu + quyền kiểm soát 1 chạm) kèm ví dụ cụ thể.",
        "key_phrases": ["balance personalization and privacy", "minimum data strictly necessary", "opt out", "foundation of customer trust"],
        "difficulty": "800+",
    },
]


def seed_syllabus_upgrade(conn: sqlite3.Connection | None = None) -> dict[str, int]:
    own_conn = conn is None
    if own_conn:
        init_db()
        conn = get_connection()

    assert conn is not None
    vocab_updated = 0
    speaking_upserted = 0
    writing_upserted = 0

    try:
        # 1. Chuẩn hóa 107 chủ đề từ vựng rời rạc về đúng 12 Chủ Đề Cốt Lõi
        rows = conn.execute("SELECT id, topic FROM vocab_items").fetchall()
        core_set = {c["topic"] for c in CORE_VOCAB_TOPICS}
        for r in rows:
            cur_topic = str(r["topic"] or "").strip()
            if cur_topic in core_set:
                continue
            mapped = _TOPIC_MAP.get(cur_topic)
            if not mapped:
                low = cur_topic.lower()
                if any(k in low for k in ("it", "tech", "cyber", "cloud", "saas", "software", "data")):
                    mapped = "IT, Tech & Digital"
                elif any(k in low for k in ("finan", "account", "bill", "tax", "audit", "econ")):
                    mapped = "Finance & Accounting"
                elif any(k in low for k in ("hr", "recruit", "pay", "train", "career", "benefit")):
                    mapped = "HR & Recruitment"
                elif any(k in low for k in ("logis", "supply", "ware", "ship", "invent", "procure")):
                    mapped = "Logistics & Supply Chain"
                elif any(k in low for k in ("market", "sale", "brand", "adver", "media", "pr")):
                    mapped = "Marketing & Sales"
                elif any(k in low for k in ("travel", "hotel", "tour", "event", "confer", "flight")):
                    mapped = "Travel & Hospitality"
                elif any(k in low for k in ("contract", "legal", "law", "complian", "policy", "warran")):
                    mapped = "Contracts & Legal"
                elif any(k in low for k in ("customer", "support", "retail", "service")):
                    mapped = "Customer Service & Retail"
                elif any(k in low for k in ("manage", "leader", "strat", "risk", "exec", "present")):
                    mapped = "Management & Strategy"
                elif any(k in low for k in ("operat", "qualit", "manuf", "safety", "energy", "esg")):
                    mapped = "Operations & Quality"
                elif any(k in low for k in ("essay", "writing", "speaking", "750", "850", "colloc")):
                    mapped = "Academic & High-Score 750+"
                else:
                    mapped = "Office & Meetings"
            conn.execute("UPDATE vocab_items SET topic = ? WHERE id = ?", (mapped, r["id"]))
            vocab_updated += 1

        # 2. Thêm 18 bài Speaking & Shadowing chia chủ đề (17 -> 35 bài)
        for sp in EXTRA_SPEAKING_PROMPTS:
            conn.execute(
                """
                INSERT OR REPLACE INTO speaking_prompts (
                    id, task_type, question_range, title, prompt_text,
                    info_card_json, image_url, prep_seconds, speak_seconds,
                    sample_answer, sample_audio_url, key_phrases_json, grammar_notes_vi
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
                    sp["sample_audio_url"],
                    json.dumps(sp.get("key_phrases", []), ensure_ascii=False),
                    sp.get("grammar_notes_vi", ""),
                ),
            )
            speaking_upserted += 1

        # 3. Thêm 9 đề Writing ETS 2026 (15 -> 24 đề)
        for wp in EXTRA_WRITING_PROMPTS:
            conn.execute(
                """
                INSERT OR REPLACE INTO writing_prompts (
                    id, part, question_range, title, prompt_text, keywords_json,
                    image_url, email_context_json, prep_seconds, write_seconds,
                    min_words, sample_answer, scoring_criteria_vi, key_phrases_json, difficulty
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    wp["id"],
                    wp["part"],
                    wp["question_range"],
                    wp["title"],
                    wp["prompt_text"],
                    json.dumps(wp.get("keywords", []), ensure_ascii=False),
                    wp.get("image_url", ""),
                    json.dumps(wp.get("email_context", {}), ensure_ascii=False),
                    wp["prep_seconds"],
                    wp["write_seconds"],
                    wp["min_words"],
                    wp["sample_answer"],
                    wp["scoring_criteria_vi"],
                    json.dumps(wp.get("key_phrases", []), ensure_ascii=False),
                    wp.get("difficulty", "750+"),
                ),
            )
            writing_upserted += 1

        conn.commit()
        distinct_topics = conn.execute("SELECT COUNT(DISTINCT topic) FROM vocab_items").fetchone()[0]
        total_speaking = conn.execute("SELECT COUNT(*) FROM speaking_prompts").fetchone()[0]
        total_writing = conn.execute("SELECT COUNT(*) FROM writing_prompts").fetchone()[0]
    finally:
        if own_conn:
            conn.close()

    return {
        "vocab_normalized_rows": vocab_updated,
        "vocab_core_topics": distinct_topics,
        "speaking_upserted": speaking_upserted,
        "total_speaking_prompts": total_speaking,
        "writing_upserted": writing_upserted,
        "total_writing_prompts": total_writing,
    }


if __name__ == "__main__":
    stats = seed_syllabus_upgrade()
    print(json.dumps({"status": "SEEDED_SYLLABUS_UPGRADE_OK", **stats}, ensure_ascii=False))
