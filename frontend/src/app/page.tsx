"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ArrowRight,
  Award,
  BookOpen,
  Compass,
  FileCheck2,
  GraduationCap,
  Headphones,
  Mail,
  Mic,
  PenTool,
  Sparkles,
  Target,
  Zap,
} from "lucide-react";
import { apiFetch } from "@/lib/api";

interface DashboardData {
  target_score: number;
  attempt_count: number;
  best_score: number;
  latest_attempt: {
    id: string;
    exam_title: string;
    listening_score: number;
    reading_score: number;
    total_score: number;
  } | null;
  vocab_stats: {
    saved_count: number;
    due_count: number;
    total_library: number;
  };
  roadmap_stats: {
    total: number;
    completed: number;
    percent: number;
    next_item: {
      id: string;
      week_number: number;
      day_number: number;
      title: string;
      target_link: string;
      est_minutes: number;
    } | null;
  };
  speaking_stats: {
    attempts: number;
    avg_accuracy: number;
  };
  weakest_hint: string;
}

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch<DashboardData>("/api/dashboard")
      .then(setData)
      .catch((e: Error) => setError(e.message));
  }, []);

  const currentScore = data?.latest_attempt?.total_score || 0;
  const progressPct = Math.min(100, Math.round((currentScore / 750) * 100));

  return (
    <div className="space-y-6">
      <section className="rounded-3xl border border-border bg-gradient-to-br from-blue-600/10 via-card to-emerald-500/10 p-6 sm:p-8 shadow-sm">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-4 max-w-xl">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-primary/10 text-primary text-xs font-bold">
              <Target className="h-4 w-4" />
              Mục tiêu TOEIC &gt; 750 · 200 Bộ đề 2026
            </div>
            <h1 className="text-3xl sm:text-4xl font-black tracking-tight">
              Chinh phục <span className="text-primary">&gt; 750+</span> 4 kỹ năng
            </h1>
            <div className="flex flex-wrap gap-3 pt-1">
              <Link
                href="/today"
                className="h-12 px-5 rounded-2xl bg-primary text-primary-foreground text-sm font-bold flex items-center gap-2 hover:opacity-90 shadow-md shadow-blue-600/20"
              >
                <Sparkles className="h-4 w-4" />
                Học Hôm Nay (2h)
              </Link>
              <Link
                href="/practice"
                className="h-12 px-5 rounded-2xl border border-border bg-card text-sm font-bold flex items-center gap-2 hover:bg-secondary"
              >
                <FileCheck2 className="h-4 w-4 text-primary" />
                Kho 200 Đề 2026
              </Link>
              <Link
                href="/writing"
                className="h-12 px-5 rounded-2xl border border-border bg-card text-sm font-bold flex items-center gap-2 hover:bg-secondary"
              >
                <PenTool className="h-4 w-4 text-indigo-600" />
                Luyện Viết Q1–8
              </Link>
              <Link
                href="/reminders"
                className="h-12 px-5 rounded-2xl border border-border bg-card text-sm font-bold flex items-center gap-2 hover:bg-secondary"
              >
                <Mail className="h-4 w-4 text-emerald-600" />
                Nhắc Email
              </Link>
            </div>
          </div>

          <div className="w-full lg:w-80 rounded-2xl border border-border bg-card p-6 shadow-sm space-y-3">
            <div className="flex items-center justify-between text-xs font-bold uppercase text-muted-foreground">
              <span>Điểm hiện tại</span>
              <Target className="h-5 w-5 text-primary" />
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-5xl font-black text-primary">{currentScore || "0"}</span>
              <span className="text-sm font-bold text-muted-foreground">/ 750+</span>
            </div>
            <div className="w-full h-3 rounded-full bg-secondary overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-blue-600 to-emerald-500 transition-all"
                style={{ width: `${progressPct}%` }}
              />
            </div>
            <div className="grid grid-cols-2 gap-2.5 pt-1 text-center">
              <div className="rounded-xl bg-secondary/70 p-2.5">
                <div className="text-[11px] font-semibold text-muted-foreground">Listening</div>
                <div className="font-extrabold text-base">{data?.latest_attempt?.listening_score ?? 0}</div>
              </div>
              <div className="rounded-xl bg-secondary/70 p-2.5">
                <div className="text-[11px] font-semibold text-muted-foreground">Reading</div>
                <div className="font-extrabold text-base">{data?.latest_attempt?.reading_score ?? 0}</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {error && (
        <div className="rounded-2xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-700 dark:text-red-300">
          API: {error}
        </div>
      )}

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <Link href="/vocabulary" className="rounded-2xl border border-border bg-card p-6 hover:border-primary/50 transition-all space-y-2">
          <div className="h-11 w-11 rounded-xl bg-amber-500/15 text-amber-600 flex items-center justify-center">
            <BookOpen className="h-6 w-6" />
          </div>
          <div className="text-3xl font-black">{data?.vocab_stats.due_count ?? 0}</div>
          <div className="text-sm font-bold text-muted-foreground">Từ cần ôn</div>
        </Link>

        <Link href="/roadmap" className="rounded-2xl border border-border bg-card p-6 hover:border-primary/50 transition-all space-y-2">
          <div className="h-11 w-11 rounded-xl bg-emerald-500/15 text-emerald-600 flex items-center justify-center">
            <Compass className="h-6 w-6" />
          </div>
          <div className="text-3xl font-black">{data?.roadmap_stats.percent ?? 0}%</div>
          <div className="text-sm font-bold text-muted-foreground">Lộ trình</div>
        </Link>

        <Link href="/speaking" className="rounded-2xl border border-border bg-card p-6 hover:border-primary/50 transition-all space-y-2">
          <div className="h-11 w-11 rounded-xl bg-purple-500/15 text-purple-600 flex items-center justify-center">
            <Mic className="h-6 w-6" />
          </div>
          <div className="text-3xl font-black">{data?.speaking_stats.avg_accuracy ?? 0}%</div>
          <div className="text-sm font-bold text-muted-foreground">Phát âm AI</div>
        </Link>

        <Link href="/practice" className="rounded-2xl border border-border bg-card p-6 hover:border-primary/50 transition-all space-y-2">
          <div className="h-11 w-11 rounded-xl bg-blue-500/15 text-blue-600 flex items-center justify-center">
            <Award className="h-6 w-6" />
          </div>
          <div className="text-3xl font-black">{data?.best_score || "—"}</div>
          <div className="text-sm font-bold text-muted-foreground">Điểm cao nhất</div>
        </Link>
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {data?.roadmap_stats.next_item && (
          <div className="lg:col-span-6 rounded-2xl border border-border bg-card p-6 flex flex-col justify-between gap-4">
            <div className="space-y-2">
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 text-xs font-bold">
                <Compass className="h-3.5 w-3.5" /> Tuần {data.roadmap_stats.next_item.week_number} · Buổi {data.roadmap_stats.next_item.day_number}
              </span>
              <h2 className="text-xl font-extrabold">{data.roadmap_stats.next_item.title}</h2>
            </div>
            <Link
              href={data.roadmap_stats.next_item.target_link}
              className="h-12 px-5 rounded-2xl bg-primary text-primary-foreground text-sm font-bold flex items-center justify-center gap-2 hover:opacity-90"
            >
              Học tiếp ngay <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
        )}

        <div className="lg:col-span-6 grid grid-cols-1 sm:grid-cols-3 gap-3">
          <Link
            href="/practice/toeic_word_pick_01"
            className="rounded-2xl border border-border bg-card p-5 hover:border-primary/50 flex flex-col justify-between gap-3"
          >
            <div className="h-11 w-11 rounded-xl bg-blue-500/15 text-blue-600 flex items-center justify-center">
              <Headphones className="h-6 w-6" />
            </div>
            <div>
              <div className="font-extrabold text-base">Nghe chọn từ</div>
              <div className="text-xs text-muted-foreground mt-0.5">36 câu bản xứ</div>
            </div>
          </Link>

          <Link
            href="/grammar"
            className="rounded-2xl border border-border bg-card p-5 hover:border-primary/50 flex flex-col justify-between gap-3"
          >
            <div className="h-11 w-11 rounded-xl bg-emerald-500/15 text-emerald-600 flex items-center justify-center">
              <GraduationCap className="h-6 w-6" />
            </div>
            <div>
              <div className="font-extrabold text-base">Ngữ pháp</div>
              <div className="text-xs text-muted-foreground mt-0.5">2.460+ câu · 12 chủ đề</div>
            </div>
          </Link>

          <Link
            href="/speaking"
            className="rounded-2xl border border-border bg-card p-5 hover:border-primary/50 flex flex-col justify-between gap-3"
          >
            <div className="h-11 w-11 rounded-xl bg-purple-500/15 text-purple-600 flex items-center justify-center">
              <Mic className="h-6 w-6" />
            </div>
            <div>
              <div className="font-extrabold text-base">Luyện nói</div>
              <div className="text-xs text-muted-foreground mt-0.5">IPA & Q1–11 AI</div>
            </div>
          </Link>
        </div>
      </section>
    </div>
  );
}
