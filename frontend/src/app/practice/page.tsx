"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import {
  Award,
  BookOpen,
  ChevronLeft,
  ChevronRight,
  Clock,
  FileCheck2,
  GraduationCap,
  Headphones,
  History,
  Layers,
  Play,
  Search,
  Zap,
} from "lucide-react";
import { apiFetch, ExamSummary } from "@/lib/api";

interface AttemptSummary {
  id: string;
  exam_id: string;
  exam_title: string;
  listening_score: number;
  reading_score: number;
  total_score: number;
}

interface ExamStatsRes {
  total: number;
  by_type: Record<string, number>;
}

const PAGE_SIZE = 18;

const TYPE_TABS = [
  { key: "ALL", label: "Tất cả" },
  { key: "full_test", label: "Full 200Q" },
  { key: "mini_test", label: "Mini 50Q" },
  { key: "listening_drill", label: "Nghe 2026" },
  { key: "reading_grammar", label: "Đọc 750+" },
  { key: "audio_word_pick", label: "Chọn từ" },
  { key: "four_skill_mix", label: "4 Kỹ năng" },
] as const;

const PART_TACTICS = [
  { part: "Part 1", label: "Tranh (6Q)", tip: "Soi V-ing (người) vs is being V3 (vật)", typeKey: "listening_drill" },
  { part: "Part 2", label: "Hỏi-Đáp (25Q)", tip: "Bắt 2 chữ đầu + tránh bẫy trả lời gián tiếp", typeKey: "listening_drill" },
  { part: "Part 3", label: "Hội thoại (39Q)", tip: "Đọc trước 3 câu hỏi, bắt giọng 3 người & bảng", typeKey: "listening_drill" },
  { part: "Part 4", label: "Bài nói (30Q)", tip: "Nghe ngữ cảnh 2 câu đầu + từ chuyển hướng", typeKey: "listening_drill" },
  { part: "Part 5", label: "Điền từ (30Q)", tip: "Xử lý từ loại trong 10s · Ôn 99 công thức", href: "/grammar" },
  { part: "Part 6", label: "Điền đoạn (16Q)", tip: "Đọc câu liền trước & sau để chọn câu điền", typeKey: "reading_grammar" },
  { part: "Part 7", label: "Đọc hiểu (54Q)", tip: "Đọc câu hỏi trước, săn từ paraphrase 2–3 đoạn", typeKey: "reading_grammar" },
];

export default function PracticeHubPage() {
  const [exams, setExams] = useState<ExamSummary[]>([]);
  const [stats, setStats] = useState<ExamStatsRes>({ total: 200, by_type: {} });
  const [attempts, setAttempts] = useState<AttemptSummary[]>([]);
  const [typeFilter, setTypeFilter] = useState("ALL");
  const [search, setSearch] = useState("");
  const [pageIdx, setPageIdx] = useState(0);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const tQ = new URLSearchParams(window.location.search).get("type");
      if (tQ) setTypeFilter(tQ);
    }
    apiFetch<ExamStatsRes>("/api/exams/stats").then(setStats).catch(() => {});
    apiFetch<ExamSummary[]>("/api/exams?limit=300").then(setExams).catch(() => {});
    apiFetch<AttemptSummary[]>("/api/attempts").then(setAttempts).catch(() => {});
  }, []);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return exams.filter((ex) => {
      if (typeFilter !== "ALL") {
        if (typeFilter === "reading_grammar") {
          if (ex.exam_type !== "reading_grammar" && ex.exam_type !== "grammar_drill") return false;
        } else if (ex.exam_type !== typeFilter) {
          return false;
        }
      }
      if (q && !ex.title.toLowerCase().includes(q) && !ex.id.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [exams, typeFilter, search]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const pagedExams = useMemo(
    () => filtered.slice(pageIdx * PAGE_SIZE, (pageIdx + 1) * PAGE_SIZE),
    [filtered, pageIdx]
  );

  const iconByType = (t: string) => {
    switch (t) {
      case "full_test":
        return { Icon: FileCheck2, label: "200 CÂU ETS", cls: "bg-blue-600/15 text-blue-600" };
      case "mini_test":
        return { Icon: Zap, label: "50 CÂU NHANH", cls: "bg-emerald-500/15 text-emerald-600" };
      case "listening_drill":
        return { Icon: Headphones, label: "NGHE 2026", cls: "bg-cyan-500/15 text-cyan-700 dark:text-cyan-300" };
      case "audio_word_pick":
        return { Icon: Headphones, label: "NGHE CHỌN TỪ", cls: "bg-amber-500/15 text-amber-600" };
      case "four_skill_mix":
        return { Icon: Layers, label: "4 KỸ NĂNG", cls: "bg-indigo-500/15 text-indigo-600" };
      case "reading_grammar":
        return { Icon: BookOpen, label: "ĐỌC 750+", cls: "bg-purple-500/15 text-purple-600" };
      default:
        return { Icon: GraduationCap, label: "NGỮ PHÁP", cls: "bg-purple-500/15 text-purple-600" };
    }
  };

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-border bg-card p-6 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="h-12 w-12 rounded-2xl bg-primary/15 text-primary flex items-center justify-center shrink-0">
            <FileCheck2 className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-black">Phòng Luyện Đề Chuẩn ETS 2026</h1>
            <p className="text-xs font-semibold text-muted-foreground">
              {stats.total || exams.length} Bộ đề · Định dạng 2026 mục tiêu &gt; 750 điểm
            </p>
          </div>
        </div>

        <div className="relative w-full sm:w-72">
          <Search className="h-4 w-4 absolute left-3.5 top-3.5 text-muted-foreground" />
          <input
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPageIdx(0);
            }}
            placeholder="Tìm đề (#01, Hybrid, 750+...)"
            className="w-full h-11 pl-10 pr-3 rounded-xl border border-border bg-background text-sm"
          />
        </div>
      </div>

      {/* Chiến thuật nhanh theo từng Part 1 -> 7 */}
      <section className="rounded-3xl border border-border bg-card p-4 sm:p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="text-xs font-black uppercase text-primary">
            🎯 Đề Cương Chiến Thuật Nhanh Theo Từng Part (Bấm để lọc đúng bộ đề luyện ngay)
          </div>
          <Link href="/syllabus" className="text-xs font-extrabold text-primary hover:underline">
            Xem Đề Cương Tổng 6 Trụ Cột →
          </Link>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2">
          {PART_TACTICS.map((pt) =>
            pt.href ? (
              <Link
                key={pt.part}
                href={pt.href}
                className="rounded-2xl border border-border bg-background hover:border-primary/50 p-3 space-y-1 transition-colors"
              >
                <div className="text-xs font-black text-emerald-600">{pt.part}</div>
                <div className="text-[11px] font-bold">{pt.label}</div>
                <div className="text-[10px] text-muted-foreground leading-snug">{pt.tip}</div>
              </Link>
            ) : (
              <button
                key={pt.part}
                type="button"
                onClick={() => {
                  setTypeFilter(pt.typeKey || "ALL");
                  setPageIdx(0);
                }}
                className={`rounded-2xl border p-3 text-left space-y-1 transition-colors ${
                  typeFilter === pt.typeKey
                    ? "border-primary bg-primary/10"
                    : "border-border bg-background hover:border-primary/50"
                }`}
              >
                <div className="text-xs font-black text-primary">{pt.part}</div>
                <div className="text-[11px] font-bold">{pt.label}</div>
                <div className="text-[10px] text-muted-foreground leading-snug">{pt.tip}</div>
              </button>
            )
          )}
        </div>
      </section>

      {/* Category Filter Bar */}
      <div className="flex flex-wrap gap-2">
        {TYPE_TABS.map((t) => {
          const count =
            t.key === "ALL"
              ? stats.total || exams.length
              : t.key === "reading_grammar"
              ? (stats.by_type.reading_grammar || 0) + (stats.by_type.grammar_drill || 0)
              : stats.by_type[t.key] || 0;
          return (
            <button
              key={t.key}
              type="button"
              onClick={() => {
                setTypeFilter(t.key);
                setPageIdx(0);
              }}
              className={`h-10 px-3.5 rounded-xl text-xs font-bold border flex items-center gap-1.5 transition-colors ${
                typeFilter === t.key
                  ? "bg-primary text-primary-foreground border-primary"
                  : "bg-card border-border text-muted-foreground hover:text-foreground"
              }`}
            >
              <span>{t.label}</span>
              <span className="px-1.5 py-0.5 rounded bg-black/10 dark:bg-white/10 text-[10px] font-black">
                {count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Pagination Header */}
      <div className="flex items-center justify-between rounded-2xl border border-border bg-card px-4 py-3 text-xs">
        <span className="font-bold text-muted-foreground">
          Hiển thị {filtered.length === 0 ? 0 : pageIdx * PAGE_SIZE + 1}–
          {Math.min((pageIdx + 1) * PAGE_SIZE, filtered.length)} / {filtered.length} bộ đề
        </span>
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={pageIdx <= 0}
            onClick={() => setPageIdx((p) => Math.max(0, p - 1))}
            className="h-9 w-9 rounded-xl border border-border flex items-center justify-center disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" />
          </button>
          <span className="font-mono font-bold px-2">
            {pageIdx + 1} / {totalPages}
          </span>
          <button
            type="button"
            disabled={pageIdx >= totalPages - 1}
            onClick={() => setPageIdx((p) => Math.min(totalPages - 1, p + 1))}
            className="h-9 w-9 rounded-xl border border-border flex items-center justify-center disabled:opacity-40"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {pagedExams.map((ex) => {
          const meta = iconByType(ex.exam_type);
          const Icon = meta.Icon;
          return (
            <div key={ex.id} className="rounded-2xl border border-border bg-card p-5 flex flex-col justify-between gap-4 shadow-sm hover:border-primary/40 transition-colors">
              <div className="flex items-start gap-3.5">
                <div className={`h-11 w-11 rounded-2xl flex items-center justify-center shrink-0 ${meta.cls}`}>
                  <Icon className="h-5 w-5" />
                </div>
                <div className="space-y-1 min-w-0">
                  <span className={`inline-block text-[10px] font-bold px-2 py-0.5 rounded-full ${meta.cls}`}>
                    {meta.label} · {ex.target_score}+
                  </span>
                  <h2 className="font-extrabold text-base leading-snug line-clamp-2">{ex.title}</h2>
                </div>
              </div>

              <div className="space-y-3">
                <div className="flex flex-wrap items-center gap-3 text-xs font-bold text-muted-foreground">
                  <span className="flex items-center gap-1">
                    <Clock className="h-3.5 w-3.5" /> {ex.duration_minutes}p
                  </span>
                  <span className="flex items-center gap-1">
                    <FileCheck2 className="h-3.5 w-3.5" /> {ex.total_questions} câu
                  </span>
                  {ex.best_score ? (
                    <span className="flex items-center gap-1 text-emerald-600">
                      <Award className="h-3.5 w-3.5" /> {ex.best_score}đ
                    </span>
                  ) : null}
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <Link
                    href={`/practice/${ex.id}?mode=exam`}
                    className="h-10 rounded-xl bg-primary text-primary-foreground text-xs font-bold flex items-center justify-center gap-1.5 hover:opacity-90"
                  >
                    <Play className="h-3.5 w-3.5" /> Thi thật
                  </Link>
                  <Link
                    href={`/practice/${ex.id}?mode=practice`}
                    className="h-10 rounded-xl border border-border bg-secondary/60 text-xs font-bold flex items-center justify-center gap-1.5 hover:bg-secondary"
                  >
                    <Zap className="h-3.5 w-3.5 text-amber-500" /> Luyện ngay
                  </Link>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {attempts.length > 0 && (
        <section className="rounded-2xl border border-border bg-card p-6 space-y-4">
          <h2 className="font-extrabold text-lg flex items-center gap-2">
            <History className="h-5 w-5 text-primary" />
            Lịch sử điểm
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {attempts.map((a) => (
              <Link
                key={a.id}
                href={`/practice/${a.exam_id}?attemptId=${a.id}`}
                className="rounded-xl border border-border p-4 hover:border-primary/50 flex items-center justify-between gap-3"
              >
                <div className="min-w-0">
                  <div className="font-bold text-sm truncate">{a.exam_title}</div>
                  <div className="text-xs text-muted-foreground mt-0.5">
                    L: {a.listening_score} · R: {a.reading_score}
                  </div>
                </div>
                <span className="text-lg font-black text-primary shrink-0">{a.total_score}</span>
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
