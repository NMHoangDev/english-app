"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import {
  ArrowRight,
  BookMarked,
  BookOpen,
  Code2,
  FileCheck2,
  Globe,
  GraduationCap,
  Headphones,
  Layers,
  MessageSquare,
  Mic,
  PenTool,
  Search,
  Sparkles,
  Target,
  Zap,
} from "lucide-react";
import { apiFetch } from "@/lib/api";

interface CommTopicItem {
  slug: string;
  category: string;
  order_index: number;
  title_vi: string;
  title_en: string;
  level: string;
  summary_vi: string;
  phrase_count: number;
  pattern_count: number;
  target_link: string;
  reflex_link: string;
  dialogue_link: string;
}

interface GrammarOutlineItem {
  topic: string;
  order_index: number;
  summary_vi: string;
  traps_vi: string;
  formula_count: number;
  question_count: number;
  target_link: string;
}

interface VocabOutlineItem {
  topic: string;
  title_vi: string;
  summary_vi: string;
  total_words: number;
  saved_words: number;
  target_link: string;
  flashcard_link: string;
}

interface SpeakingIpaGroup {
  key: string;
  title: string;
  count: number;
  tip_vi: string;
  target_link: string;
}

interface SpeakingEtsTask {
  task_type: string;
  range: string;
  title: string;
  count: number;
  timing: string;
  template_vi: string;
  target_link: string;
}

interface WritingOutlineItem {
  part: number;
  range: string;
  title: string;
  count: number;
  min_words: string;
  template_vi: string;
  target_link: string;
}

interface ToeicPartItem {
  part: string;
  name: string;
  skill: string;
  tactic_vi: string;
  target_link: string;
}

interface SyllabusResponse {
  summary: {
    comm_topics: number;
    comm_phrases: number;
    comm_patterns: number;
    grammar_topics: number;
    grammar_formulas: number;
    grammar_questions: number;
    vocab_topics: number;
    vocab_total: number;
    ipa_total: number;
    speaking_total: number;
    writing_total: number;
    exams_total: number;
    questions_total: number;
  };
  communication: { life: CommTopicItem[]; it: CommTopicItem[] };
  grammar: GrammarOutlineItem[];
  vocabulary: VocabOutlineItem[];
  speaking: {
    ipa_total: number;
    prompts_total: number;
    ipa_groups: SpeakingIpaGroup[];
    shadowing_count: number;
    shadowing_link: string;
    ets_tasks: SpeakingEtsTask[];
  };
  writing: WritingOutlineItem[];
  toeic_parts: ToeicPartItem[];
}

type PillarTab = "all" | "communication" | "grammar" | "vocabulary" | "speaking" | "writing_toeic";

export default function SyllabusPage() {
  const [data, setData] = useState<SyllabusResponse | null>(null);
  const [tab, setTab] = useState<PillarTab>("all");
  const [search, setSearch] = useState("");

  useEffect(() => {
    apiFetch<SyllabusResponse>("/api/syllabus").then(setData).catch(() => {});
  }, []);

  const q = search.trim().toLowerCase();

  const filteredLife = useMemo(
    () =>
      (data?.communication.life || []).filter(
        (t) => !q || `${t.title_vi} ${t.title_en} ${t.summary_vi}`.toLowerCase().includes(q)
      ),
    [data, q]
  );
  const filteredIt = useMemo(
    () =>
      (data?.communication.it || []).filter(
        (t) => !q || `${t.title_vi} ${t.title_en} ${t.summary_vi}`.toLowerCase().includes(q)
      ),
    [data, q]
  );
  const filteredGrammar = useMemo(
    () =>
      (data?.grammar || []).filter(
        (g) => !q || `${g.topic} ${g.summary_vi} ${g.traps_vi}`.toLowerCase().includes(q)
      ),
    [data, q]
  );
  const filteredVocab = useMemo(
    () =>
      (data?.vocabulary || []).filter(
        (v) => !q || `${v.topic} ${v.title_vi} ${v.summary_vi}`.toLowerCase().includes(q)
      ),
    [data, q]
  );

  if (!data) {
    return (
      <div className="py-12 text-center space-y-2">
        <Sparkles className="h-7 w-7 text-primary mx-auto animate-pulse" />
        <p className="text-sm font-bold text-muted-foreground">Đang tải Đề Cương Tổng Hợp 6 Trụ Cột...</p>
      </div>
    );
  }

  const s = data.summary;

  return (
    <div className="space-y-6 pb-12">
      {/* Hero Banner */}
      <section className="rounded-3xl border border-border bg-gradient-to-br from-blue-600/12 via-card to-emerald-500/10 p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="flex items-start gap-3.5">
            <div className="h-12 w-12 rounded-2xl bg-primary text-primary-foreground flex items-center justify-center shadow-md shrink-0">
              <BookMarked className="h-6 w-6" />
            </div>
            <div>
              <h1 className="text-2xl sm:text-3xl font-black tracking-tight">
                Đề Cương Học Theo Chủ Đề (6 Trụ Cột)
              </h1>
              <p className="text-xs sm:text-sm text-muted-foreground mt-1">
                Nhìn một màn hình nắm trọn bản đồ kiến thức Giao tiếp Cuộc sống/IT &amp; TOEIC &gt; 750 — bấm vào bất kỳ chủ đề nào để học &amp; luyện tập ngay.
              </p>
            </div>
          </div>

          <Link
            href="/today"
            className="h-10 px-4 rounded-xl bg-primary text-primary-foreground text-xs font-extrabold inline-flex items-center gap-1.5 shadow-sm hover:opacity-90"
          >
            <Sparkles className="h-4 w-4" /> Vào lịch học hôm nay
          </Link>
        </div>

        {/* 6 Stat Cards */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
          {[
            { label: "Giao tiếp & IT", value: `${s.comm_topics} chủ đề`, sub: `${s.comm_patterns} mẫu câu`, tabKey: "communication" as PillarTab, cls: "text-blue-600" },
            { label: "Ngữ pháp cốt lõi", value: `${s.grammar_topics} chuyên đề`, sub: `${s.grammar_formulas} công thức`, tabKey: "grammar" as PillarTab, cls: "text-emerald-600" },
            { label: "Từ vựng chuẩn", value: `${s.vocab_topics} chủ đề`, sub: `${s.vocab_total.toLocaleString("vi-VN")} từ`, tabKey: "vocabulary" as PillarTab, cls: "text-amber-600" },
            { label: "Nói & Phát âm", value: `${s.ipa_total + s.speaking_total} bài`, sub: `${s.ipa_total} IPA · ${s.speaking_total} Nói`, tabKey: "speaking" as PillarTab, cls: "text-purple-600" },
            { label: "Luyện Viết ETS", value: `${s.writing_total} đề`, sub: "Q1–5 · Email · Essay", tabKey: "writing_toeic" as PillarTab, cls: "text-indigo-600" },
            { label: "Kho Đề TOEIC", value: `${s.exams_total} bộ đề`, sub: `${s.questions_total.toLocaleString("vi-VN")} câu`, tabKey: "writing_toeic" as PillarTab, cls: "text-rose-600" },
          ].map((card) => (
            <button
              key={card.label}
              type="button"
              onClick={() => setTab(card.tabKey)}
              className="rounded-2xl border border-border bg-card p-3.5 text-left hover:border-primary/50 transition-all space-y-0.5"
            >
              <div className="text-[11px] font-bold text-muted-foreground">{card.label}</div>
              <div className={`text-lg font-black ${card.cls}`}>{card.value}</div>
              <div className="text-[11px] font-semibold text-muted-foreground">{card.sub}</div>
            </button>
          ))}
        </div>

        {/* Filter Tabs + Quick Search */}
        <div className="flex flex-col lg:flex-row gap-2.5">
          <div className="flex flex-wrap gap-1.5">
            {[
              { id: "all", label: "Tất cả (6 trụ cột)" },
              { id: "communication", label: `Giao tiếp & IT (${s.comm_topics})` },
              { id: "grammar", label: `Ngữ pháp (${s.grammar_topics})` },
              { id: "vocabulary", label: `Từ vựng (${s.vocab_topics})` },
              { id: "speaking", label: `Luyện nói & IPA` },
              { id: "writing_toeic", label: `Viết & Part 1–7` },
            ].map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id as PillarTab)}
                className={`h-9 px-3.5 rounded-xl text-xs font-extrabold border transition-colors ${
                  tab === t.id
                    ? "bg-primary text-primary-foreground border-primary shadow-sm"
                    : "bg-card border-border text-muted-foreground hover:text-foreground"
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>

          <div className="relative flex-1 min-w-0">
            <Search className="h-4 w-4 text-muted-foreground absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Tìm nhanh chủ đề trong đề cương (vd: Standup, Tenses, Finance, Part 7)..."
              className="w-full h-9 pl-10 pr-4 rounded-xl border border-border bg-card text-xs font-semibold focus:outline-none focus:ring-2 focus:ring-primary/40"
            />
          </div>
        </div>
      </section>

      {/* TRỤ CỘT 1: GIAO TIẾP CUỘC SỐNG (12) & IT (12) */}
      {(tab === "all" || tab === "communication") && (
        <section className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-black text-xl">
              <MessageSquare className="h-5 w-5 text-blue-600" />
              1. Đề Cương Giao Tiếp Thực Chiến ({s.comm_topics} Chủ Đề · {s.comm_phrases} Từ Khóa · {s.comm_patterns} Mẫu Câu)
            </div>
            <Link href="/communication" className="text-xs font-extrabold text-primary hover:underline">
              Mở Studio Giao Tiếp &amp; IT →
            </Link>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {/* 12 Chủ đề Cuộc Sống */}
            <div className="rounded-3xl border border-border bg-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5 text-sm font-black text-emerald-700 dark:text-emerald-300">
                  <Globe className="h-4 w-4" /> 12 Chủ Đề Cuộc Sống (Ngày lẻ · 07h/12h/22h)
                </span>
                <span className="text-xs font-bold text-muted-foreground">{filteredLife.length}/12</span>
              </div>
              <div className="space-y-2">
                {filteredLife.map((t) => (
                  <div
                    key={t.slug}
                    className="rounded-2xl border border-border bg-background p-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 hover:border-emerald-500/40 transition-colors"
                  >
                    <div className="min-w-0">
                      <div className="font-extrabold text-sm">
                        {t.order_index}. {t.title_vi}
                      </div>
                      <div className="text-xs text-muted-foreground line-clamp-1 mt-0.5">{t.summary_vi}</div>
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      <Link
                        href={t.target_link}
                        className="h-8 px-2.5 rounded-lg border border-border bg-card hover:bg-secondary text-[11px] font-bold inline-flex items-center"
                      >
                        36 câu
                      </Link>
                      <Link
                        href={t.reflex_link}
                        className="h-8 px-2.5 rounded-lg bg-emerald-600 text-white text-[11px] font-extrabold inline-flex items-center gap-1 hover:opacity-90"
                      >
                        <Zap className="h-3 w-3" /> Phản xạ
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* 12 Chủ đề IT & Tech */}
            <div className="rounded-3xl border border-border bg-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5 text-sm font-black text-indigo-700 dark:text-indigo-300">
                  <Code2 className="h-4 w-4" /> 12 Chủ Đề IT &amp; Tech (Ngày chẵn · 07h/12h/22h)
                </span>
                <span className="text-xs font-bold text-muted-foreground">{filteredIt.length}/12</span>
              </div>
              <div className="space-y-2">
                {filteredIt.map((t) => (
                  <div
                    key={t.slug}
                    className="rounded-2xl border border-border bg-background p-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 hover:border-indigo-500/40 transition-colors"
                  >
                    <div className="min-w-0">
                      <div className="font-extrabold text-sm">
                        {t.order_index}. {t.title_vi}
                      </div>
                      <div className="text-xs text-muted-foreground line-clamp-1 mt-0.5">{t.summary_vi}</div>
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      <Link
                        href={t.target_link}
                        className="h-8 px-2.5 rounded-lg border border-border bg-card hover:bg-secondary text-[11px] font-bold inline-flex items-center"
                      >
                        36 câu
                      </Link>
                      <Link
                        href={t.reflex_link}
                        className="h-8 px-2.5 rounded-lg bg-indigo-600 text-white text-[11px] font-extrabold inline-flex items-center gap-1 hover:opacity-90"
                      >
                        <Zap className="h-3 w-3" /> Phản xạ
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>
      )}

      {/* TRỤ CỘT 2: NGỮ PHÁP CỐT LÕI (12 CHUYÊN ĐỀ) */}
      {(tab === "all" || tab === "grammar") && (
        <section className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-black text-xl">
              <GraduationCap className="h-5 w-5 text-emerald-600" />
              2. Đề Cương Ngữ Pháp Cốt Lõi ({s.grammar_topics} Chuyên Đề · {s.grammar_formulas} Công Thức · {s.grammar_questions.toLocaleString("vi-VN")} Câu)
            </div>
            <Link href="/grammar" className="text-xs font-extrabold text-primary hover:underline">
              Mở Ngân Hàng Ngữ Pháp →
            </Link>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
            {filteredGrammar.map((g) => (
              <div
                key={g.topic}
                className="rounded-2xl border border-border bg-card p-4 flex flex-col justify-between gap-3 hover:border-emerald-500/40 transition-colors"
              >
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 text-[11px] font-extrabold">
                      {g.formula_count} công thức
                    </span>
                    <span className="text-[11px] font-bold text-muted-foreground">
                      {g.question_count} câu hỏi
                    </span>
                  </div>
                  <h3 className="font-black text-sm leading-snug">{g.topic}</h3>
                  <p className="text-xs text-muted-foreground line-clamp-2">{g.summary_vi}</p>
                </div>

                <Link
                  href={g.target_link}
                  className="h-9 px-3 rounded-xl bg-secondary hover:bg-primary hover:text-primary-foreground text-xs font-extrabold flex items-center justify-between transition-colors"
                >
                  <span>Xem công thức &amp; Luyện ngay</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* TRỤ CỘT 3: TỪ VỰNG 12 CHỦ ĐỀ CỐT LÕI */}
      {(tab === "all" || tab === "vocabulary") && (
        <section className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-black text-xl">
              <BookOpen className="h-5 w-5 text-amber-600" />
              3. Đề Cương Từ Vựng Chuẩn ({s.vocab_topics} Chủ Đề Cốt Lõi · {s.vocab_total.toLocaleString("vi-VN")} Từ)
            </div>
            <Link href="/vocabulary?mode=topics" className="text-xs font-extrabold text-primary hover:underline">
              Mở Kho Từ Vựng Theo Chủ Đề →
            </Link>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
            {filteredVocab.map((v) => (
              <div
                key={v.topic}
                className="rounded-2xl border border-border bg-card p-4 flex flex-col justify-between gap-3 hover:border-amber-500/40 transition-colors"
              >
                <div className="space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="px-2.5 py-0.5 rounded-full bg-amber-500/15 text-amber-700 dark:text-amber-300 text-[11px] font-extrabold">
                      {v.total_words} từ
                    </span>
                    <span className="text-[11px] font-bold text-muted-foreground">
                      Đã lưu SRS: {v.saved_words}
                    </span>
                  </div>
                  <h3 className="font-black text-sm">{v.topic}</h3>
                  <div className="text-xs font-bold text-primary">{v.title_vi}</div>
                  <p className="text-xs text-muted-foreground line-clamp-2">{v.summary_vi}</p>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <Link
                    href={v.target_link}
                    className="h-9 px-2.5 rounded-xl border border-border bg-background hover:bg-secondary text-xs font-bold flex items-center justify-center gap-1"
                  >
                    <BookOpen className="h-3.5 w-3.5" /> Học từ
                  </Link>
                  <Link
                    href={v.flashcard_link}
                    className="h-9 px-2.5 rounded-xl bg-amber-500 text-white text-xs font-extrabold flex items-center justify-center gap-1 hover:opacity-90"
                  >
                    <Layers className="h-3.5 w-3.5" /> Flashcard
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* TRỤ CỘT 4: LUYỆN NÓI & PHÁT ÂM (IPA + SHADOWING + KHUNG TRẢ LỜI Q1–11) */}
      {(tab === "all" || tab === "speaking") && (
        <section className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-black text-xl">
              <Mic className="h-5 w-5 text-purple-600" />
              4. Đề Cương Luyện Nói &amp; Phát Âm ({data.speaking.ipa_total} IPA · {data.speaking.prompts_total} Bài Nói AI)
            </div>
            <Link href="/speaking" className="text-xs font-extrabold text-primary hover:underline">
              Mở Studio Luyện Nói →
            </Link>
          </div>

          {/* 4 Nhóm IPA + Shadowing */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            {data.speaking.ipa_groups.map((ig) => (
              <Link
                key={ig.key}
                href={ig.target_link}
                className="rounded-2xl border border-border bg-card p-4 hover:border-purple-500/50 transition-colors flex flex-col justify-between gap-2"
              >
                <div className="space-y-1">
                  <span className="px-2 py-0.5 rounded-full bg-purple-500/15 text-purple-700 dark:text-purple-300 text-[10px] font-extrabold">
                    IPA · {ig.count} âm
                  </span>
                  <div className="font-black text-sm">{ig.title}</div>
                  <p className="text-[11px] text-muted-foreground leading-relaxed">{ig.tip_vi}</p>
                </div>
                <span className="text-xs font-extrabold text-primary inline-flex items-center gap-1">
                  Luyện phát âm <ArrowRight className="h-3 w-3" />
                </span>
              </Link>
            ))}

            <Link
              href={data.speaking.shadowing_link}
              className="rounded-2xl border-2 border-purple-500/35 bg-purple-500/8 p-4 hover:border-purple-500 transition-colors flex flex-col justify-between gap-2"
            >
              <div className="space-y-1">
                <span className="px-2 py-0.5 rounded-full bg-purple-600 text-white text-[10px] font-extrabold">
                  SHADOWING · {data.speaking.shadowing_count} bài
                </span>
                <div className="font-black text-sm">Nhại Giọng Công Sở, IT &amp; Đời Sống</div>
                <p className="text-[11px] text-muted-foreground leading-relaxed">
                  Luyện nối âm, trọng âm, ngữ điệu bản xứ US/UK/AU qua 12 đoạn thực chiến.
                </p>
              </div>
              <span className="text-xs font-extrabold text-purple-700 dark:text-purple-300 inline-flex items-center gap-1">
                <Headphones className="h-3.5 w-3.5" /> Nhại giọng ngay →
              </span>
            </Link>
          </div>

          {/* 5 Dạng TOEIC Speaking Q1–11 kèm Khung công thức */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
            {data.speaking.ets_tasks.map((task) => (
              <div
                key={task.task_type}
                className="rounded-2xl border border-border bg-card p-4 flex flex-col justify-between gap-3"
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="px-2.5 py-0.5 rounded-full bg-purple-600 text-white text-[11px] font-black">
                      {task.range} ({task.count} đề)
                    </span>
                    <span className="text-[11px] font-bold text-muted-foreground">{task.timing}</span>
                  </div>
                  <h3 className="font-black text-sm">{task.title}</h3>
                  <div className="rounded-xl bg-secondary/50 border border-border p-3 text-xs leading-relaxed">
                    <span className="font-extrabold text-primary block mb-0.5">📋 Khung trả lời mẫu:</span>
                    {task.template_vi}
                  </div>
                </div>
                <Link
                  href={task.target_link}
                  className="h-9 px-3 rounded-xl bg-purple-600 text-white text-xs font-extrabold flex items-center justify-between hover:opacity-90"
                >
                  <span>Luyện nói dạng {task.range}</span>
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* TRỤ CỘT 5 & 6: LUYỆN VIẾT (24 ĐỀ) & CHIẾN THUẬT PART 1–7 (200 ĐỀ) */}
      {(tab === "all" || tab === "writing_toeic") && (
        <div className="space-y-6">
          {/* Luyện Viết */}
          <section className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2 font-black text-xl">
                <PenTool className="h-5 w-5 text-indigo-600" />
                5. Đề Cương Luyện Viết ETS 2026 ({s.writing_total} Đề · Khung Mẫu 200/200)
              </div>
              <Link href="/writing" className="text-xs font-extrabold text-primary hover:underline">
                Mở Studio Luyện Viết →
              </Link>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {data.writing.map((w) => (
                <div
                  key={w.part}
                  className="rounded-2xl border border-border bg-card p-5 flex flex-col justify-between gap-3"
                >
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <span className="px-2.5 py-0.5 rounded-full bg-indigo-600 text-white text-[11px] font-black">
                        {w.range} ({w.count} đề)
                      </span>
                      <span className="text-[11px] font-bold text-muted-foreground">{w.min_words}</span>
                    </div>
                    <h3 className="font-black text-base">{w.title}</h3>
                    <div className="rounded-xl bg-indigo-500/8 border border-indigo-500/20 p-3 text-xs leading-relaxed">
                      <span className="font-extrabold text-indigo-700 dark:text-indigo-300 block mb-0.5">
                        📋 Khung viết ăn điểm:
                      </span>
                      {w.template_vi}
                    </div>
                  </div>
                  <Link
                    href={w.target_link}
                    className="h-10 px-4 rounded-xl bg-indigo-600 text-white text-xs font-extrabold flex items-center justify-between hover:opacity-90"
                  >
                    <span>Thực hành {w.range} ngay</span>
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              ))}
            </div>
          </section>

          {/* Chiến thuật Part 1–7 */}
          <section className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2 font-black text-xl">
                <FileCheck2 className="h-5 w-5 text-rose-600" />
                6. Đề Cương Chiến Thuật TOEIC Part 1–7 ({s.exams_total} Bộ Đề ETS 2026)
              </div>
              <Link href="/practice" className="text-xs font-extrabold text-primary hover:underline">
                Mở Phòng Luyện 200 Đề →
              </Link>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {data.toeic_parts.map((tp) => (
                <div
                  key={tp.part}
                  className="rounded-2xl border border-border bg-card p-4 flex flex-col justify-between gap-3"
                >
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-black text-sm text-primary">{tp.part}</span>
                      <span
                        className={`px-2 py-0.5 rounded-full text-[10px] font-extrabold ${
                          tp.skill === "Listening"
                            ? "bg-cyan-500/15 text-cyan-700 dark:text-cyan-300"
                            : "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300"
                        }`}
                      >
                        {tp.skill}
                      </span>
                    </div>
                    <div className="text-xs font-extrabold">{tp.name}</div>
                    <p className="text-xs text-muted-foreground leading-relaxed">{tp.tactic_vi}</p>
                  </div>
                  <Link
                    href={tp.target_link}
                    className="h-9 px-3 rounded-xl bg-secondary hover:bg-primary hover:text-primary-foreground text-xs font-extrabold flex items-center justify-between transition-colors"
                  >
                    <span className="inline-flex items-center gap-1">
                      <Target className="h-3.5 w-3.5" /> Luyện {tp.part}
                    </span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
