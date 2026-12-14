from __future__ import annotations

import json
import urllib.request
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:3020"


def http_check(path: str, expected_ct: str = "") -> int:
    with urllib.request.urlopen(f"{BASE}{path}", timeout=10) as r:
        ct = r.headers.get("Content-Type", "")
        if expected_ct:
            assert expected_ct in ct, f"{path}: expected {expected_ct}, got {ct}"
        return r.status


def main() -> None:
    assert http_check("/api/health", "application/json") == 200
    assert http_check("/media/audio/toeic_full_01_p1_q1.mp3", "audio/mpeg") == 200
    assert http_check("/media/images/p1_office_laptop.svg", "image/svg") == 200
    assert http_check("/api/audio/tts?text=reimburse&voice=US_F", "audio/mpeg") == 200

    console_errors: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []

    routes = [
        ("/today", "Flashcard Hôm Nay"),
        ("/syllabus", "Đề Cương Học Theo Chủ Đề"),
        ("/communication", "Studio Giao Tiếp Cuộc Sống & IT"),
        ("/communication?topic=it_daily_standup&mode=reflex", "Bấm Nói Phản Xạ"),
        ("/", "Chinh phục"),
        ("/roadmap", "Lộ trình chinh phục TOEIC > 750"),
        ("/practice", "Phòng Luyện Đề Chuẩn ETS 2026"),
        ("/practice/toeic_full_02?mode=practice", "Part 1"),
        ("/practice/toeic_word_pick_01?mode=practice", "Audio Chọn Từ"),
        ("/grammar", "Ngân hàng Ngữ pháp Chuẩn"),
        ("/speaking", "Studio Luyện Nói"),
        ("/writing", "Studio Luyện Viết ETS 2026"),
        ("/vocabulary", "120 Ngày"),
        ("/reminders", "Nhắc Học Tự Động Qua Email"),
        ("/crawler", "Agent-Reach Collector"),
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on("response", lambda res: failed_requests.append(f"{res.status} {res.url}") if res.status >= 400 else None)

        for route, expected_text in routes:
            page.goto(f"{BASE}{route}", wait_until="networkidle", timeout=20000)
            body_text = page.inner_text("body")
            assert expected_text in body_text, f"Route {route} missing text: {expected_text}"

        # Kiểm tra Left Sidebar desktop (12 mục gồm cả Đề cương & Giao tiếp & IT)
        page.goto(f"{BASE}/", wait_until="networkidle")
        assert page.locator("aside nav a").count() == 12

        # Kiểm tra Trang Đề Cương Tổng Hợp 6 Trụ Cột (/syllabus)
        page.goto(f"{BASE}/syllabus", wait_until="networkidle")
        page.wait_for_selector("text=Đề Cương Học Theo Chủ Đề (6 Trụ Cột)", timeout=5000)
        page.locator("button:has-text('Luyện nói & IPA')").click()
        page.wait_for_selector("text=Khung trả lời mẫu:", timeout=5000)

        # Kiểm tra Studio Giao tiếp Cuộc sống & IT (Desktop + Mobile 390x844 không tràn ngang)
        page.goto(f"{BASE}/communication", wait_until="networkidle")
        page.wait_for_selector("text=Studio Giao Tiếp Cuộc Sống & IT", timeout=5000)
        page.locator("button:has-text('IT & Tech (12)')").click()
        page.wait_for_selector("text=Họp Daily Standup", timeout=5000)
        page.locator("button:has-text('Luyện Nói Phản Xạ')").first.click()
        page.wait_for_selector("text=Bấm Nói Phản Xạ", timeout=5000)
        page.locator("button:has-text('Xem câu mẫu & Nghe')").click()
        page.wait_for_selector("text=Câu phản xạ chuẩn bản xứ", timeout=5000)
        page.locator("button:has-text('Hội Thoại & Shadowing')").first.click()
        page.wait_for_selector("text=Phát cả đoạn hội thoại", timeout=5000)

        # Kiểm tra Speaking Templates & Shadowing 12 bài + IPA 4 nhóm
        page.goto(f"{BASE}/speaking?tab=toeic&type=express_opinion", wait_until="networkidle")
        page.wait_for_selector("text=Khung O-R-E-O 60 Giây", timeout=5000)

        # Kiểm tra Responsive Mobile 390x844 trên tab điện thoại độc lập (0px horizontal overflow)
        mobile_page = browser.new_page(viewport={"width": 390, "height": 844})
        mobile_page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        mobile_page.on("pageerror", lambda err: page_errors.append(str(err)))
        mobile_page.on("response", lambda res: failed_requests.append(f"{res.status} {res.url}") if res.status >= 400 else None)
        for mobile_route in ("/syllabus", "/communication", "/vocabulary?mode=topics", "/today?day=2"):
            mobile_page.goto(f"{BASE}{mobile_route}", wait_until="networkidle")
            mobile_page.wait_for_timeout(300)
            overflow = mobile_page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            assert overflow <= 1, f"Mobile horizontal overflow on {mobile_route}: {overflow}px"
        mobile_page.close()

        # Kiểm tra Writing Studio (Q1-5 Ảnh, chấm Rubric)
        page.goto(f"{BASE}/writing", wait_until="networkidle")
        page.wait_for_selector("text=Studio Luyện Viết ETS 2026", timeout=5000)
        page.locator("textarea").fill("An open laptop sits neatly beside a ceramic mug on the wooden office desk.")
        page.locator("button:has-text('Chấm Rubric ETS')").click()
        page.wait_for_selector("text=Kết Quả Chấm ETS Writing", timeout=5000)

        # Kiểm tra Sóng não (bật Alpha 10 Hz -> khi phát Audio tự động chuyển sang Tạm ngưng)
        page.locator("aside button:has-text('Alpha')").first.click()
        page.wait_for_selector("text=Đang phát · 10 Hz", timeout=5000)

        # Kiểm tra Today Mobile-First (Ngày 2/120 có cả Ôn hôm qua & Mới hôm nay + Lật thẻ 3D + Auto-Pause khi phát Audio)
        page.goto(f"{BASE}/today?day=2", wait_until="networkidle")
        page.wait_for_selector("text=NGÀY 2/120", timeout=5000)
        page.locator("button:has-text('Ôn hôm qua')").click()
        page.locator("#listening button[title='Phát Audio']").click()
        page.wait_for_selector("text=Tạm ngưng (đang nghe Audio)", timeout=5000)
        page.locator("#listening button[title='Tạm dừng']").click()
        page.wait_for_selector("text=Đang phát · 10 Hz", timeout=5000)
        page.locator("text=Chạm thẻ để lật").first.click()
        page.wait_for_selector("text=Nghe câu ví dụ", timeout=5000)

        # Kiểm tra Reminders Email Preview
        page.goto(f"{BASE}/reminders", wait_until="networkidle")
        page.wait_for_selector("text=Xem Trước Giao Diện Mobile", timeout=5000)
        page.locator("button:has-text('15:00 Chiều')").click()
        page.wait_for_selector("text=Tiêu đề:", timeout=5000)

        # Kiểm tra Practice Audio Word-Pick
        page.goto(f"{BASE}/practice/toeic_word_pick_01?mode=practice", wait_until="networkidle")
        page.locator("button:has(span:text-is('B'))").first.click()
        page.wait_for_selector("text=Giải thích ngữ pháp & đáp án chuẩn", timeout=5000)

        # Kiểm tra Grammar: Lý thuyết đầy đủ công thức+ví dụ đầu trang + chọn chủ đề 2 (12 quy tắc) & chủ đề 4
        page.goto(f"{BASE}/grammar", wait_until="networkidle")
        page.wait_for_selector("text=LÝ THUYẾT TRỌNG TÂM CẦN NẮM TRƯỚC KHI LÀM BÀI", timeout=5000)
        page.wait_for_selector("text=Trọn bộ Công thức & Ví dụ chi tiết", timeout=5000)
        page.locator("button:has-text('2. Verb Tenses')").click()
        page.wait_for_selector("text=12 quy tắc", timeout=5000)
        page.locator("button:has-text('4. Relative Clauses')").click()
        page.wait_for_selector("text=Mệnh đề quan hệ", timeout=5000)
        page.locator("button:has(span:text-is('A'))").first.click()
        page.wait_for_selector("text=Công thức:", timeout=5000)

        # Kiểm tra Vocabulary 120 Ngày (GĐ4 N91-120) + Flashcard
        page.goto(f"{BASE}/vocabulary", wait_until="networkidle")
        page.wait_for_selector("text=Chọn Ngày Học (N1 → N120)", timeout=5000)
        page.locator("button:has-text('N91–120')").click()
        page.locator("button:has-text('N120')").click()
        page.wait_for_selector("text=Danh sách từ vựng Ngày 120", timeout=5000)
        page.locator("button:has-text('Ôn Flashcard SM-2')").click()
        page.wait_for_selector("text=Nhấn vào thẻ để lật", timeout=5000)

        browser.close()

    assert not console_errors, f"Console errors: {console_errors}"
    assert not page_errors, f"Page errors: {page_errors}"
    assert not failed_requests, f"Failed HTTP requests: {failed_requests}"
    print(json.dumps({"e2e_routes_checked": len(routes), "sidebar_links": 12, "mobile_overflow_px": 0, "console_errors": 0, "page_errors": 0, "failed_requests": 0, "status": "ALL_LIVE_E2E_PASSED"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
