# Hướng Dẫn Deploy Toàn Hệ Thống Lên Vercel (Full 100% Tính Năng: 200 Đề, Audio, Nói AI Whisper, Viết ETS & Email 4 Khung Giờ)

## 1. Tại sao cần mô hình Hybrid (Vercel Frontend + Python Backend)?
- **Frontend Next.js (`frontend`)** deploy trực tiếp lên **Vercel** để nhận **HTTPS tự động** (rất quan trọng vì trình duyệt **iPhone Safari / Android Chrome chỉ cho phép bật Micro ghi âm Speaking AI qua HTTPS**) và tốc độ CDN toàn cầu.
- **Backend FastAPI (`backend`)** chứa **SQLite WAL (`toeic650.db` 200 bộ đề + tiến độ học)**, **160+ file MP3**, mô hình **AI `faster-whisper` + `ffmpeg`**, và **Scheduler chạy nền 24/7 gửi Email lúc 07:00 / 12:00 / 15:00 / 22:00**. Vercel Serverless không lưu file SQLite bền vững và không chạy tiến trình nền 24/7, nên Backend chạy riêng tại **VPS / Railway / Render Docker** hoặc **Cloudflare Tunnel từ máy Windows**.
- Nhờ `next.config.mjs` cấu hình proxy `/api/*` và `/media/*` qua biến môi trường **`BACKEND_ORIGIN`**, toàn bộ trình duyệt & điện thoại chỉ gọi cùng 1 domain `https://ten-app-cua-ban.vercel.app` -> **0 lỗi CORS, 0 lỗi Mixed Content**.

---

## 2. Bước 1 — Đưa Backend Lên Mạng (Chọn 1 trong 2 cách)

### Cách A: Chạy nhanh miễn phí bằng Cloudflare Tunnel ngay từ máy Windows (5 giây)
1. Bật Backend trên máy như bình thường (`port 8020`).
2. Chạy lệnh tạo HTTPS Tunnel trỏ vào cổng `8020`:
   ```powershell
   cloudflared tunnel --url http://127.0.0.1:8020
   ```
3. Copy đường link HTTPS dạng `https://xxxx-yyyy.trycloudflare.com` (hoặc domain cố định nếu dùng Cloudflare Named Tunnel).

### Cách B: Deploy Backend Docker 24/7 lên Railway / Render / VPS cá nhân
1. Dùng sẵn tệp **`backend/Dockerfile`** và **`backend/requirements.txt`**.
2. Gắn persistent volume vào thư mục **`/app/data`** (nếu muốn mang nguyên dữ liệu hiện có lên server, copy tệp `backend/data/toeic650.db` vào volume này; nếu để trống, container sẽ tự seed đủ 200 đề + 1.540 từ + 15 đề Viết ở lần khởi động đầu tiên).
3. Khai báo biến môi trường trong **`backend/.env.example`**:
   - `TOEIC_SMTP_USER`, `TOEIC_SMTP_PASSWORD` (16 ký tự), `TOEIC_MAIL_TO`
   - `TOEIC_PUBLIC_URL=https://ten-app-cua-ban.vercel.app`
4. Lấy URL công khai HTTPS của Backend (ví dụ `https://toeic-backend.up.railway.app`).

---

## 3. Bước 2 — Deploy Frontend Lên Vercel

1. Đẩy mã nguồn lên GitHub (lưu ý file **`.gitignore`** đã tự chặn `backend/data/*.db` để không bao giờ lộ Gmail App Password lên GitHub).
2. Vào **Vercel Dashboard → Add New Project → Import Repository**.
3. Ở mục **Root Directory**, bấm **Edit** và chọn đúng thư mục:
   ```text
   frontend
   ```
4. Ở mục **Environment Variables**, thêm biến:
   - Key: **`BACKEND_ORIGIN`**
   - Value: URL HTTPS của Backend ở Bước 1 (ví dụ `https://toeic-backend.up.railway.app`, **không có dấu `/` ở cuối**).
5. Bấm **Deploy** và chờ Vercel build xong domain `https://ten-app-cua-ban.vercel.app`.

---

## 4. Bước 3 — Đồng Bộ Link Trong Email Sang Domain Vercel

1. Mở **`https://ten-app-cua-ban.vercel.app/reminders`**.
2. Ở ô **Link Web mở trên điện thoại**, đổi từ `http://192.168.1.2:3020` sang **`https://ten-app-cua-ban.vercel.app`**.
3. Bấm **Lưu Cấu Hình** → **Gửi Email Thử Ngay**.
4. Từ lúc này, **mọi nút trong Email (`07:00`, `12:00`, `15:00`, `22:00`)** khi bấm trên điện thoại qua Wi-Fi hay 4G/5G ở bất cứ đâu đều mở thẳng vào domain Vercel HTTPS với đầy đủ Audio, Flashcard 3D, Luyện Nói AI Micro và Luyện Viết ETS 2026!
