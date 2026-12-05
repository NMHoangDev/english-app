# TOEIC 650+ Mastery Studio (2026 · 120-Day 4-Skill Training System)

Hệ thống luyện thi TOEIC toàn diện 4 kỹ năng (**Nghe · Nói · Đọc · Viết**) hướng tới mục tiêu **650–750+**, tích hợp lộ trình đồng bộ **120 ngày**, **200 bộ đề chuẩn ETS 2026**, **1.540 từ vựng Flashcard 3D + Sóng não**, **12 chuyên đề Ngữ pháp (4.364+ câu + 99 công thức ví dụ song ngữ)**, chấm **Speaking AI (`faster-whisper`)**, chấm **Writing ETS Q1–8**, và **Email nhắc học 4 khung giờ kèm link 1-chạm**.

## Cấu trúc thư mục

- `frontend/` — Next.js 15 + React + Tailwind CSS + Web Audio Binaural Brainwaves (`Vercel Root Directory: frontend`)
- `backend/` — FastAPI + SQLite WAL + `edge-tts` / `faster-whisper` / Email Scheduler (`Dockerfile` sẵn sàng deploy Railway/Render/VPS)
- `VERCEL_DEPLOY_GUIDE.md` — Hướng dẫn deploy Hybrid Vercel Frontend + Persistent Backend
- `start_all.bat` — Khởi chạy nhanh 2 dịch vụ trên Windows Local (`:8020` và `:3020`)

## Chạy nhanh trên máy cá nhân (Local)

### 1. Backend FastAPI (`http://127.0.0.1:8020`)
```bash
cd backend
pip install -r requirements.txt
python scripts/seed_toeic_bank.py
python scripts/seed_2026_upgrade.py
uvicorn app:app --host 127.0.0.1 --port 8020
```

### 2. Frontend Next.js (`http://127.0.0.1:3020`)
```bash
cd frontend
npm install
npm run build
npm run start
```

### 3. Chạy kiểm thử Backend & TypeScript
```bash
# Backend
cd backend && pytest -v tests/test_toeic_api.py

# Frontend
cd frontend && npm run typecheck && npm run build
```

## Deploy lên Vercel (Production HTTPS)

Xem chi tiết 3 bước tại [VERCEL_DEPLOY_GUIDE.md](./VERCEL_DEPLOY_GUIDE.md).
