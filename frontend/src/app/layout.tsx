import type { Metadata } from "next";
import { AppShell } from "@/components/AppShell";
import "./globals.css";

export const metadata: Metadata = {
  title: "Aevum TOEIC 650+ Studio — Luyện Đề, Nghe Bản Xứ, Nói AI & SRS",
  description:
    "Nền tảng luyện thi Tiếng Anh mục tiêu 650+ chuẩn ETS: Full Test 200 câu, Audio đa giọng bản xứ, Audio Chọn Từ, Ngữ pháp 4 đáp án, Luyện Nói AI & Từ vựng SRS.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi" suppressHydrationWarning>
      <body>
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
