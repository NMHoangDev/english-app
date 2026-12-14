"use client";

import { useEffect, useMemo, useState } from "react";
import {
  Award,
  CheckCircle2,
  Clock,
  Eye,
  FileText,
  Image as ImageIcon,
  Mail,
  PenTool,
  Send,
  Sparkles,
  Volume2,
} from "lucide-react";
import { playStudySfx } from "@/components/SoundscapeProvider";
import { apiFetch, playAudioUrl } from "@/lib/api";

interface WritingPrompt {
  id: string;
  part: number;
  question_range: string;
  title: string;
  prompt_text: string;
  keywords: string[];
  image_url: string;
  email_context: { from?: string; subject?: string; body?: string };
  prep_seconds: number;
  write_seconds: number;
  min_words: number;
  sample_answer: string;
  scoring_criteria_vi: string;
  key_phrases: string[];
  difficulty: string;
}

interface WritingEvalRes {
  id: string;
  word_count: number;
  keyword_hits: Array<{ keyword: string; matched: boolean }>;
  grammar_score: number;
  vocab_score: number;
  task_score: number;
  estimated_raw_score: number;
  max_raw_score: number;
  estimated_ets_score: number;
  feedback_vi: string;
  suggestions: string[];
}

interface WritingAttemptItem {
  id: string;
  prompt_title: string;
  question_range: string;
  word_count: number;
  estimated_raw_score: number;
  max_raw_score: number;
  estimated_ets_score: number;
}

const WRITING_TEMPLATES: Record<1 | 2 | 3, { title: string; steps: string[]; phrases: string[] }> = {
  1: {
    title: "📋 Đề Cương & Công Thức Q1–Q5 (Đạt 3/3)",
    steps: [
      "Công thức vàng: [Chủ ngữ cụ thể] + is/are V-ing (hoặc sits/stands) + [Tân ngữ chứa từ khóa 1 & 2] + [Cụm nơi chốn].",
      "Được phép chia thì động từ hoặc đổi số ít/số nhiều cho từ khóa cho sẵn (miễn giữ đúng từ loại gốc).",
      "Kiểm tra nhanh 3 lỗi mất điểm: thiếu mạo từ (a/an/the), sai chia động từ chủ ngữ số ít, sai chính tả.",
    ],
    phrases: ["is sitting next to", "are gathered around", "carefully reviewing", "stacked neatly on"],
  },
  2: {
    title: "📋 Đề Cương & Khung Viết Email Q6–Q7 (Đạt 5/5)",
    steps: [
      "1. Mở đầu: Dear Mr./Ms. [Tên], + Cảm ơn / Xin lỗi sự cố ngay câu đầu.",
      "2. Thân bài: Tách 1–2 đoạn ngắn giải quyết ĐỦ 100% các câu hỏi / yêu cầu trong đề bài.",
      "3. Chốt hành động: Nêu mốc thời gian hoặc đề nghị phản hồi ('Please let me know if...').",
      "4. Kết thư: Best regards, + Chức danh/Tên (75–120 từ là đẹp nhất).",
    ],
    phrases: ["Thank you for reaching out", "Please accept our sincere apologies", "Would it be possible to", "Please feel free to contact me"],
  },
  3: {
    title: "📋 Đề Cương & Khung Bài Luận Q8 250–300 Từ (Đạt 5/5)",
    steps: [
      "Đoạn 1 (Mở bài · 2–3 câu): Nêu bối cảnh + Khẳng định rõ lập trường ('I strongly believe/agree that...').",
      "Đoạn 2 (Thân bài 1): 'First of all, ...' + Giải thích + Ví dụ thực tế ('For instance, ...').",
      "Đoạn 3 (Thân bài 2): 'Second / Furthermore, ...' + Lợi ích thứ 2 rõ ràng.",
      "Đoạn 4 (Nhượng bộ · ăn điểm 800+): 'Admittedly, critics point out that ... However, ...'",
      "Đoạn 5 (Kết bài · 2 câu): 'In conclusion, ...' tóm tắt lại 2 ý chính.",
    ],
    phrases: ["I strongly agree that", "To begin with", "For instance", "Admittedly,... However,...", "In conclusion"],
  },
};

export default function WritingStudioPage() {
  const [partTab, setPartTab] = useState<1 | 2 | 3>(1);
  const [prompts, setPrompts] = useState<WritingPrompt[]>([]);
  const [activeId, setActiveId] = useState("");
  const [text, setText] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [evalRes, setEvalRes] = useState<WritingEvalRes | null>(null);
  const [attempts, setAttempts] = useState<WritingAttemptItem[]>([]);
  const [showSample, setShowSample] = useState(false);
  const [secLeft, setSecLeft] = useState<number | null>(null);

  const loadHistory = () => {
    apiFetch<WritingAttemptItem[]>("/api/writing/attempts").then(setAttempts).catch(() => {});
  };

  useEffect(() => {
    if (typeof window !== "undefined") {
      const pQ = Number(new URLSearchParams(window.location.search).get("part") || 0);
      if (pQ === 1 || pQ === 2 || pQ === 3) setPartTab(pQ);
    }
    apiFetch<WritingPrompt[]>("/api/writing/prompts")
      .then((list) => {
        setPrompts(list);
        if (list.length > 0) setActiveId(list[0].id);
      })
      .catch(() => {});
    loadHistory();
  }, []);

  const filtered = useMemo(() => prompts.filter((p) => p.part === partTab), [prompts, partTab]);
  const active = useMemo(
    () => filtered.find((p) => p.id === activeId) || filtered[0] || null,
    [filtered, activeId]
  );

  useEffect(() => {
    if (filtered.length > 0 && !filtered.some((p) => p.id === activeId)) {
      setActiveId(filtered[0].id);
      setText("");
      setEvalRes(null);
      setShowSample(false);
      setSecLeft(null);
    }
  }, [partTab, filtered, activeId]);

  useEffect(() => {
    if (secLeft === null || secLeft <= 0) return;
    const t = setTimeout(() => setSecLeft((s) => (s !== null ? s - 1 : null)), 1000);
    return () => clearTimeout(t);
  }, [secLeft]);

  const wordCount = useMemo(() => {
    const m = text.trim().match(/[A-Za-z0-9']+/g);
    return m ? m.length : 0;
  }, [text]);

  const handleGrade = async () => {
    if (!active || !text.trim()) return;
    setSubmitting(true);
    try {
      const res = await apiFetch<WritingEvalRes>("/api/writing/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt_id: active.id, submitted_text: text }),
      });
      setEvalRes(res);
      playStudySfx(res.estimated_ets_score >= 140 ? "milestone" : "correct");
      loadHistory();
    } finally {
      setSubmitting(false);
    }
  };

  const formatTimer = (sec: number) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${m}:${s < 10 ? "0" : ""}${s}`;
  };

  return (
    <div className="space-y-6 pb-10">
      <section className="rounded-3xl border border-border bg-card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="h-12 w-12 rounded-2xl bg-indigo-500/15 text-indigo-600 flex items-center justify-center shrink-0">
            <PenTool className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-black">Studio Luyện Viết ETS 2026</h1>
            <p className="text-xs font-semibold text-muted-foreground">
              Q1–5 Đặt câu ảnh · Q6–7 Email công sở · Q8 Bài luận 300 từ (Thang 0–200)
            </p>
          </div>
        </div>

        <div className="flex rounded-2xl border border-border p-1 bg-secondary/40 gap-1">
          {[
            [1, "Q1–5 Ảnh", ImageIcon],
            [2, "Q6–7 Email", Mail],
            [3, "Q8 Bài luận", FileText],
          ].map(([k, lbl, IconComp]) => {
            const Icon = IconComp as typeof PenTool;
            return (
              <button
                key={String(k)}
                type="button"
                onClick={() => setPartTab(Number(k) as 1 | 2 | 3)}
                className={`h-10 px-4 rounded-xl text-xs font-bold flex items-center gap-1.5 transition-colors ${
                  partTab === k ? "bg-primary text-primary-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <Icon className="h-4 w-4" />
                {String(lbl)}
              </button>
            );
          })}
        </div>
      </section>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Sidebar danh sách đề Viết */}
        <aside className="lg:col-span-4 space-y-2.5">
          {filtered.map((p) => (
            <button
              key={p.id}
              type="button"
              onClick={() => {
                setActiveId(p.id);
                setText("");
                setEvalRes(null);
                setShowSample(false);
                setSecLeft(null);
              }}
              className={`w-full text-left rounded-2xl border p-4 transition-all ${
                active?.id === p.id
                  ? "border-primary bg-primary/10 ring-2 ring-blue-500/20"
                  : "border-border bg-card hover:bg-secondary/50"
              }`}
            >
              <div className="flex items-center justify-between text-[11px] font-extrabold text-primary">
                <span>{p.question_range}</span>
                <span className="px-2 py-0.5 rounded bg-secondary text-foreground">{p.difficulty}</span>
              </div>
              <div className="font-bold text-sm mt-1">{p.title}</div>
            </button>
          ))}

          {attempts.length > 0 && (
            <div className="rounded-2xl border border-border bg-card p-4 space-y-2">
              <div className="text-xs font-black uppercase text-muted-foreground">Điểm Viết Gần Đây</div>
              {attempts.slice(0, 5).map((a) => (
                <div key={a.id} className="flex items-center justify-between text-xs py-1 border-b border-border/60 last:border-0">
                  <span className="truncate font-semibold pr-2">{a.prompt_title}</span>
                  <span className="font-black text-primary shrink-0">
                    {a.estimated_raw_score}/{a.max_raw_score} ({a.estimated_ets_score}đ)
                  </span>
                </div>
              ))}
            </div>
          )}
        </aside>

        {/* Khu vực soạn bài & Chấm Rubric ETS 2026 */}
        {active && (
          <div className="lg:col-span-8 space-y-4">
            {/* Đề cương & Khung mẫu câu theo từng phần */}
            <div className="rounded-3xl border border-indigo-500/25 bg-indigo-500/8 p-4 sm:p-5 space-y-2.5 text-xs">
              <div className="font-black text-sm text-indigo-700 dark:text-indigo-300">
                {WRITING_TEMPLATES[partTab].title}
              </div>
              <ul className="space-y-1 text-foreground/90">
                {WRITING_TEMPLATES[partTab].steps.map((st, idx) => (
                  <li key={idx} className="leading-relaxed">• {st}</li>
                ))}
              </ul>
              <div className="flex flex-wrap gap-1.5 pt-1">
                {WRITING_TEMPLATES[partTab].phrases.map((ph) => (
                  <span
                    key={ph}
                    className="px-2.5 py-1 rounded-lg bg-card border border-indigo-500/25 font-bold text-[11px] text-indigo-700 dark:text-indigo-300"
                  >
                    {ph}
                  </span>
                ))}
              </div>
            </div>

            <div className="rounded-3xl border border-border bg-card p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="px-3 py-1 rounded-full bg-indigo-500/15 text-indigo-700 dark:text-indigo-300 text-xs font-extrabold">
                  {active.question_range} · Tối thiểu {active.min_words} từ
                </span>
                <div className="flex items-center gap-2">
                  {secLeft !== null ? (
                    <span className="h-9 px-3 rounded-xl bg-amber-500/15 text-amber-700 dark:text-amber-300 font-mono text-xs font-black flex items-center gap-1.5">
                      <Clock className="h-4 w-4" /> {formatTimer(secLeft)}
                    </span>
                  ) : (
                    <button
                      type="button"
                      onClick={() => setSecLeft(active.write_seconds)}
                      className="h-9 px-3 rounded-xl border border-border text-xs font-bold flex items-center gap-1.5 hover:bg-secondary"
                    >
                      <Clock className="h-3.5 w-3.5" /> Bấm giờ ({Math.round(active.write_seconds / 60)}p)
                    </button>
                  )}
                </div>
              </div>

              <h2 className="text-xl font-black">{active.title}</h2>
              <p className="text-sm font-medium leading-relaxed">{active.prompt_text}</p>

              {active.image_url && (
                <img
                  src={active.image_url}
                  alt={active.title}
                  className="w-full max-w-md rounded-2xl border border-border"
                />
              )}

              {active.email_context?.body && (
                <div className="rounded-2xl border border-border bg-secondary/40 p-4 space-y-1.5 text-sm">
                  <div className="text-xs font-bold text-muted-foreground">
                    From: {active.email_context.from} · Subject: <b>{active.email_context.subject}</b>
                  </div>
                  <p className="whitespace-pre-line font-medium pt-1">{active.email_context.body}</p>
                </div>
              )}

              {active.keywords.length > 0 && (
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-bold text-muted-foreground">Từ khóa gợi ý/bắt buộc:</span>
                  {active.keywords.map((kw) => {
                    const hit = text.toLowerCase().includes(kw.toLowerCase().slice(0, Math.max(3, kw.length - 1)));
                    return (
                      <span
                        key={kw}
                        className={`px-3 py-1 rounded-xl text-xs font-extrabold border transition-colors ${
                          hit
                            ? "bg-emerald-500/15 border-emerald-500/40 text-emerald-700 dark:text-emerald-300"
                            : "bg-secondary border-border text-foreground"
                        }`}
                      >
                        {hit ? "✓ " : ""}{kw}
                      </span>
                    );
                  })}
                </div>
              )}

              <div className="space-y-2">
                <textarea
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  rows={active.part === 3 ? 10 : active.part === 2 ? 7 : 3}
                  placeholder={
                    active.part === 1
                      ? "Viết 1 câu hoàn chỉnh chứa đủ 2 từ khóa trên..."
                      : active.part === 2
                      ? "Dear ..., \n\nViết email phản hồi đầy đủ các ý..."
                      : "Triển khai bài luận khoảng 250–300 từ (Mở bài -> 2 Thân bài -> Kết bài)..."
                  }
                  className="w-full rounded-2xl border border-border bg-background p-4 text-base leading-relaxed focus:outline-none focus:ring-2 focus:ring-primary/40"
                />
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <span className="font-bold text-muted-foreground">
                    Số từ: <b className={wordCount >= active.min_words ? "text-emerald-600" : "text-amber-600"}>{wordCount}</b> / {active.min_words}+
                  </span>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => setShowSample((s) => !s)}
                      className="h-10 px-4 rounded-xl border border-border text-xs font-bold flex items-center gap-1.5 hover:bg-secondary"
                    >
                      <Eye className="h-4 w-4" /> {showSample ? "Ẩn bài mẫu" : "Xem bài mẫu"}
                    </button>
                    <button
                      type="button"
                      disabled={submitting || !text.trim()}
                      onClick={handleGrade}
                      className="h-10 px-5 rounded-xl bg-primary text-primary-foreground text-xs font-black flex items-center gap-1.5 disabled:opacity-50"
                    >
                      <Send className="h-4 w-4" /> {submitting ? "Đang chấm..." : "Chấm Rubric ETS"}
                    </button>
                  </div>
                </div>
              </div>
            </div>

            {evalRes && (
              <div className="rounded-3xl border border-emerald-500/35 bg-emerald-500/5 p-6 space-y-4 animate-celebrate">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center gap-2 font-black text-lg">
                    <Award className="h-6 w-6 text-emerald-600" /> Kết Quả Chấm ETS Writing
                  </div>
                  <div className="flex gap-2 text-xs font-black">
                    <span className="px-3 py-1.5 rounded-xl bg-card border border-border">
                      Raw: {evalRes.estimated_raw_score}/{evalRes.max_raw_score}
                    </span>
                    <span className="px-3 py-1.5 rounded-xl bg-emerald-600 text-white">
                      {evalRes.estimated_ets_score} / 200
                    </span>
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-3 text-center">
                  <div className="rounded-2xl bg-card border border-border p-3">
                    <div className="text-[11px] font-bold text-muted-foreground">Đáp ứng đề</div>
                    <div className="text-xl font-black text-primary">{evalRes.task_score}%</div>
                  </div>
                  <div className="rounded-2xl bg-card border border-border p-3">
                    <div className="text-[11px] font-bold text-muted-foreground">Ngữ pháp</div>
                    <div className="text-xl font-black">{evalRes.grammar_score}%</div>
                  </div>
                  <div className="rounded-2xl bg-card border border-border p-3">
                    <div className="text-[11px] font-bold text-muted-foreground">Từ vựng</div>
                    <div className="text-xl font-black">{evalRes.vocab_score}%</div>
                  </div>
                </div>

                <p className="text-sm font-bold text-foreground">{evalRes.feedback_vi}</p>

                {evalRes.suggestions.length > 0 && (
                  <ul className="space-y-1 text-xs text-muted-foreground">
                    {evalRes.suggestions.map((sg, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <CheckCircle2 className="h-4 w-4 text-primary shrink-0 mt-0.5" />
                        <span>{sg}</span>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            )}

            {showSample && (
              <div className="rounded-3xl border border-border bg-card p-6 space-y-3 animate-fade-up">
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2 font-black text-sm text-primary">
                    <Sparkles className="h-4 w-4" /> Bài Mẫu Chuẩn ETS 5/5 (2026)
                  </div>
                  <button
                    type="button"
                    onClick={() =>
                      playAudioUrl(
                        `/api/audio/tts?text=${encodeURIComponent(active.sample_answer.slice(0, 480))}&voice=US_F`
                      )
                    }
                    className="h-9 px-3 rounded-xl bg-primary/10 text-primary text-xs font-extrabold flex items-center gap-1.5"
                  >
                    <Volume2 className="h-4 w-4" /> Nghe mẫu US
                  </button>
                </div>
                <p className="whitespace-pre-line text-sm leading-relaxed bg-secondary/40 rounded-2xl p-4">
                  {active.sample_answer}
                </p>
                <div className="text-xs font-semibold text-muted-foreground">{active.scoring_criteria_vi}</div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
