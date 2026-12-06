# 🚀 CẨM NANG ĐẨY TOÀN BỘ SOURCE LÊN GITHUB & CHẠY WINDOWS VPS 24/7 VỚI PUBLIC IP (AEVUM + TOEIC 650+ STUDIO)

*(Bản đồng bộ đặt sẵn trong repo độc lập `NMHoangDev/english-app.git` — xem đầy đủ kiến trúc & hướng dẫn ở đầu repo)*

- **Kho Tri Thức Tổng Biệt Đội Aevum:** `https://github.com/NMHoangDev/agent_staff_aveum.git` (`main`)
- **Kho App Tiếng Anh TOEIC 650+ Studio:** `https://github.com/NMHoangDev/english-app.git` (`main`)

---

## 1. SETUP NHANH TRÊN WINDOWS VPS 24/7 (3 BƯỚC)

### Bước 1: Cài môi trường nền (PowerShell Administrator)
```powershell
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12
winget install -e --id OpenJS.NodeJS.LTS
winget install -e --id Gyan.FFmpeg
```

### Bước 2: Clone & chạy Script Setup 24/7 (1-Click)
```powershell
git clone https://github.com/NMHoangDev/english-app.git C:\toeic-650-mastery
cd C:\toeic-650-mastery
powershell -ExecutionPolicy Bypass -File .\setup_windows_vps_24_7.ps1
```
Script tự động:
1. Cài Python dependencies + tự seed `toeic650.db` (200 bộ đề 2026, 1.540 từ vựng 120 ngày, 12 chuyên đề Ngữ pháp, 15 đề Viết).
2. Chạy `npm install && npm run build`.
3. Mở **Windows Firewall** cổng **`3020`** (giữ cổng `8020` khóa nội bộ `127.0.0.1`).
4. Đăng ký 2 Windows Scheduled Task **`AevumTOEIC-Backend`** và **`AevumTOEIC-Frontend`** chạy nền 24/7 bằng `SYSTEM`, tự bật lại sau khi VPS reboot hoặc crash.

### Bước 3: Mở cổng Cloud Firewall & Cấu hình `/reminders`
1. Mở thêm **Inbound TCP `3020`** (hoặc `80/443` nếu dùng Caddy HTTPS) trên trang quản trị nhà cung cấp VPS.
2. Mở `http://<PUBLIC_IP_VPS>:3020/reminders`:
   - Nhập Gmail nhận/gửi + **Gmail App Password (16 ký tự)**.
   - Đặt **Link Web mở trên điện thoại** = `http://<PUBLIC_IP_VPS>:3020` (hoặc `https://<DOMAIN>` nếu dùng Caddy HTTPS với `sslip.io` / tên miền riêng để bật được Micro Speaking trên điện thoại).
   - Bấm **Lưu Cấu Hình** → **Gửi Email Thử Ngay**.

---

## 2. ĐẨY CẬP NHẬT CODE LÊN GITHUB SAU NÀY
```powershell
git add -A
git commit -m "chore: update english-app"
git push origin main
```
*(Tệp `.gitignore` đã tự động chặn `toeic650.db`, `.env`, `tts_cache/`, `node_modules/` và `.next/` nên không bao giờ lộ App Password hay rác lên GitHub).*
