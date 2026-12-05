"use client";

import { useEffect, useState } from "react";
import {
  AlertTriangle,
  BookOpen,
  BookmarkPlus,
  CheckCircle2,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  GraduationCap,
  Lightbulb,
  Sparkles,
  Volume2,
  XCircle,
} from "lucide-react";
import { QuickSaveWordModal } from "@/components/QuickSaveWordModal";
import { playStudySfx } from "@/components/SoundscapeProvider";
import { apiFetch, playAudioUrl, QuestionItem } from "@/lib/api";

interface GrammarTheory {
  topic: string;
  order_index?: number;
  summary_vi: string;
  formulas: string[];
  signal_words: string[];
  examples: Array<{ formula?: string; usage_vi?: string; en: string; vi: string }>;
  traps_vi: string;
}

interface TopicInfo extends GrammarTheory {
  count: number;
}

interface GrammarQuestionsRes {
  topic: string;
  theory: GrammarTheory | null;
  total: number;
  limit: number;
  offset: number;
  items: QuestionItem[];
}

const PAGE_SIZE = 20;

export default function GrammarPage() {
  const [topics, setTopics] = useState<TopicInfo[]>([]);
  const [selectedTopic, setSelectedTopic] = useState("");
  const [pageIdx, setPageIdx] = useState(0);
  const [theory, setTheory] = useState<GrammarTheory | null>(null);
  const [theoryOpen, setTheoryOpen] = useState(true);
  const [totalQuestions, setTotalQuestions] = useState(0);
  const [questions, setQuestions] = useState<QuestionItem[]>([]);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [saveModal, setSaveModal] = useState<{
    word: string;
    ipa?: string;
    pos?: string;
    meaning: string;
    example?: string;
    qid: string;
  } | null>(null);

  useEffect(() => {
    apiFetch<TopicInfo[]>("/api/grammar/topics")
      .then((list) => {
        setTopics(list);
        if (list.length > 0) {
          const urlTopic =
            typeof window !== "undefined"
              ? new URLSearchParams(window.location.search).get("topic")
              : null;
          const matched = urlTopic ? list.find((t) => t.topic === urlTopic) : null;
          setSelectedTopic(matched ? matched.topic : list[0].topic);
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!selectedTopic) return;
    setTheoryOpen(true);
    const params = new URLSearchParams({
      topic: selectedTopic,
      limit: String(PAGE_SIZE),
      offset: String(pageIdx * PAGE_SIZE),
    });
    apiFetch<GrammarQuestionsRes>(`/api/grammar/questions?${params.toString()}`)
      .then((res) => {
        setTheory(res.theory);
        setTotalQuestions(res.total);
        setQuestions(res.items);
      })
      .catch(() => {});
  }, [selectedTopic, pageIdx]);

  const totalPages = Math.max(1, Math.ceil(totalQuestions / PAGE_SIZE));
  const correctCount = questions.filter((q) => answers[q.id] === q.correct_option).length;
  const answeredCount = questions.filter((q) => Boolean(answers[q.id])).length;

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-border bg-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="h-12 w-12 rounded-2xl bg-emerald-500/15 text-emerald-600 flex items-center justify-center shrink-0">
            <GraduationCap className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-black">Ngân hàng Ngữ pháp Chuẩn</h1>
            <p className="text-xs font-semibold text-muted-foreground">12 chuyên đề · &ge; 205 câu / chuyên đề</p>
          </div>
        </div>
        <div className="rounded-2xl bg-secondary/70 px-4 py-2.5 text-sm font-bold flex items-center gap-2">
          <CheckCircle2 className="h-4 w-4 text-emerald-600" />
          <span>{correctCount}/{answeredCount}</span>
          <span className="text-muted-foreground">({totalQuestions} câu)</span>
        </div>
      </div>

      {/* 12 Topic Buttons (Short & Clean) */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-2.5">
        {topics.map((t) => {
          const [enPart, viPart] = t.topic.split(" (");
          const viClean = viPart ? viPart.replace(")", "") : "";
          const active = selectedTopic === t.topic;
          return (
            <button
              key={t.topic}
              type="button"
              onClick={() => {
                setSelectedTopic(t.topic);
                setPageIdx(0);
              }}
              className={`p-3.5 rounded-2xl border text-left transition-all flex items-center justify-between gap-2 ${
                active
                  ? "bg-primary text-primary-foreground border-primary shadow-md shadow-blue-600/15"
                  : "bg-card border-border hover:bg-secondary/60"
              }`}
            >
              <div className="min-w-0">
                <div className="text-xs font-extrabold truncate">{enPart}</div>
                {viClean && (
                  <div className={`text-[11px] truncate ${active ? "text-primary-foreground/80" : "text-muted-foreground"}`}>
                    {viClean}
                  </div>
                )}
              </div>
              <span
                className={`text-xs font-black px-2 py-0.5 rounded-lg shrink-0 ${
                  active ? "bg-white/20 text-white" : "bg-secondary text-foreground"
                }`}
              >
                {t.count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Lý thuyết Chuyên đề luôn hiển thị ở đầu trang */}
      {theory && (
        <section className="rounded-3xl border-2 border-primary/25 bg-gradient-to-br from-blue-500/5 via-card to-emerald-500/5 overflow-hidden">
          <div className="px-5 py-4 border-b border-border flex items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 rounded-xl bg-primary/15 text-primary flex items-center justify-center shrink-0">
                <BookOpen className="h-5 w-5" />
              </div>
              <div>
                <div className="text-[11px] font-bold uppercase text-primary">LÝ THUYẾT TRỌNG TÂM CẦN NẮM TRƯỚC KHI LÀM BÀI</div>
                <h2 className="font-extrabold text-lg">{theory.topic}</h2>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setTheoryOpen((v) => !v)}
              title={theoryOpen ? "Thu gọn" : "Mở rộng"}
              className="h-10 w-10 rounded-xl border border-border bg-card flex items-center justify-center hover:bg-secondary"
            >
              {theoryOpen ? <ChevronUp className="h-5 w-5" /> : <ChevronDown className="h-5 w-5" />}
            </button>
          </div>

          {theoryOpen && (
            <div className="p-5 space-y-5">
              <p className="text-sm font-medium leading-relaxed">{theory.summary_vi}</p>

              {/* Dấu hiệu nhận biết + Bẫy 650+ */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <div className="rounded-2xl border border-border bg-card p-4 space-y-2">
                  <div className="font-bold text-xs uppercase text-emerald-600 flex items-center gap-1.5">
                    <Sparkles className="h-4 w-4" /> Dấu hiệu nhận biết nhanh
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {theory.signal_words.map((s, i) => (
                      <span
                        key={i}
                        className="px-2.5 py-1 rounded-lg bg-emerald-500/10 border border-emerald-500/25 text-xs font-semibold"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="rounded-2xl border border-amber-500/30 bg-amber-500/10 p-4 text-xs flex items-start gap-2.5">
                  <AlertTriangle className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
                  <div className="space-y-1">
                    <div className="font-extrabold uppercase text-amber-700 dark:text-amber-300">
                      Bẫy hay gặp (650+)
                    </div>
                    <p className="leading-relaxed font-medium">{theory.traps_vi}</p>
                  </div>
                </div>
              </div>

              {/* Trọn bộ Công thức + Cách dùng + Ví dụ song ngữ cho từng quy tắc */}
              <div className="space-y-2.5">
                <div className="font-extrabold text-xs uppercase text-primary flex items-center gap-1.5">
                  <Lightbulb className="h-4 w-4" /> Trọn bộ Công thức &amp; Ví dụ chi tiết ({theory.examples.length} quy tắc)
                </div>
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-3.5">
                  {theory.examples.map((ex, i) => {
                    const formulaText = ex.formula || theory.formulas[i] || `Quy tắc ${i + 1}`;
                    return (
                      <div
                        key={i}
                        className="rounded-2xl border border-border bg-card p-4 space-y-2.5 flex flex-col justify-between hover:border-primary/40 transition-colors"
                      >
                        <div className="space-y-2">
                          <div className="rounded-xl bg-primary/10 border border-primary/20 px-3 py-2 font-mono text-xs font-bold text-primary leading-relaxed">
                            {formulaText}
                          </div>
                          {ex.usage_vi && (
                            <p className="text-xs text-muted-foreground leading-relaxed">{ex.usage_vi}</p>
                          )}
                        </div>

                        <button
                          type="button"
                          onClick={() =>
                            playAudioUrl(`/api/audio/tts?text=${encodeURIComponent(ex.en)}&voice=US_F`)
                          }
                          className="text-left rounded-xl bg-secondary/60 hover:bg-secondary p-3 space-y-1 transition-colors"
                        >
                          <div className="flex items-start justify-between gap-2 text-sm font-bold">
                            <span>“{ex.en}”</span>
                            <Volume2 className="h-4 w-4 text-primary shrink-0 mt-0.5" />
                          </div>
                          <p className="text-xs text-muted-foreground leading-relaxed">{ex.vi}</p>
                        </button>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          )}
        </section>
      )}

      {/* Pagination Bar */}
      <div className="flex items-center justify-between rounded-2xl border border-border bg-card px-4 py-3 text-xs">
        <span className="font-bold text-muted-foreground">
          {pageIdx * PAGE_SIZE + 1}–{Math.min((pageIdx + 1) * PAGE_SIZE, totalQuestions)} / {totalQuestions}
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

      {/* Question Cards */}
      <div className="space-y-4">
        {questions.map((q, idx) => {
          const chosen = answers[q.id];
          const globalNum = pageIdx * PAGE_SIZE + idx + 1;
          return (
            <div key={q.id} className="rounded-2xl border border-border bg-card p-6 space-y-4">
              <div className="flex items-center justify-between">
                <span className="px-3 py-1 rounded-xl bg-primary/10 text-primary text-xs font-black">
                  #{globalNum}
                </span>
                <button
                  type="button"
                  title="Nghe câu hoàn chỉnh"
                  onClick={() =>
                    playAudioUrl(
                      `/api/audio/tts?text=${encodeURIComponent(
                        q.prompt.replace("______", q.options[q.correct_option] || "")
                      )}&voice=US_F`
                    )
                  }
                  className="h-9 w-9 rounded-xl border border-border flex items-center justify-center hover:bg-secondary text-primary"
                >
                  <Volume2 className="h-4 w-4" />
                </button>
              </div>

              {q.group_passage && (
                <div className="rounded-xl bg-secondary/40 p-3.5 text-xs whitespace-pre-line border border-border">
                  {q.group_passage}
                </div>
              )}

              <p className="text-lg font-semibold leading-relaxed">{q.prompt}</p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {Object.entries(q.options).map(([k, val]) => {
                  const isAns = q.correct_option === k;
                  const isSel = chosen === k;
                  let cls = "border-border bg-background hover:bg-secondary/60";
                  if (chosen) {
                    if (isAns) cls = "border-emerald-500 bg-emerald-500/10 text-emerald-800 dark:text-emerald-200 font-semibold";
                    else if (isSel) cls = "border-red-500 bg-red-500/10 text-red-800 dark:text-red-200";
                  }
                  return (
                    <button
                      key={k}
                      type="button"
                      onClick={() => {
                        playStudySfx(isAns ? "correct" : "wrong");
                        setAnswers((p) => ({ ...p, [q.id]: k }));
                      }}
                      className={`p-4 rounded-2xl border text-base text-left flex items-center justify-between gap-2 transition-colors ${cls}`}
                    >
                      <div className="flex items-center gap-3">
                        <span className="h-7 w-7 rounded-full border border-current/25 flex items-center justify-center font-extrabold text-xs shrink-0">
                          {k}
                        </span>
                        <span>{val}</span>
                      </div>
                      {chosen && isAns && <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />}
                      {chosen && isSel && !isAns && <XCircle className="h-5 w-5 text-red-600 shrink-0" />}
                    </button>
                  );
                })}
              </div>

              {chosen && (
                <div className="rounded-2xl border border-blue-500/30 bg-blue-500/5 p-4 space-y-2.5 text-xs">
                  {q.grammar_formula && (
                    <div className="font-mono font-bold text-primary">Công thức: {q.grammar_formula}</div>
                  )}
                  <p className="leading-relaxed">{q.explanation_vi}</p>
                  {q.transcript_vi && <p className="text-muted-foreground italic">{q.transcript_vi}</p>}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
                    {Object.entries(q.distractor_analysis || {}).map(([k, r]) => (
                      <div key={k} className="rounded-xl bg-card border border-border px-3 py-1.5">
                        <strong>{k}:</strong> {r}
                      </div>
                    ))}
                  </div>
                  {q.key_vocab?.length > 0 && (
                    <div className="flex flex-wrap gap-2 pt-1">
                      {q.key_vocab.map((kv, i) => (
                        <button
                          key={`${kv.word}_${i}`}
                          type="button"
                          onClick={() =>
                            setSaveModal({
                              word: kv.word,
                              ipa: kv.ipa,
                              pos: kv.pos,
                              meaning: kv.meaning_vi,
                              example: kv.example,
                              qid: q.id,
                            })
                          }
                          className="px-3 py-1.5 rounded-xl bg-card border border-emerald-500/40 text-emerald-700 dark:text-emerald-300 font-bold flex items-center gap-1"
                        >
                          <BookmarkPlus className="h-3.5 w-3.5" /> {kv.word}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Pagination Bottom */}
      <div className="flex items-center justify-between rounded-2xl border border-border bg-card px-4 py-3 text-sm">
        <button
          type="button"
          disabled={pageIdx <= 0}
          onClick={() => {
            setPageIdx((p) => Math.max(0, p - 1));
            window.scrollTo({ top: 0, behavior: "smooth" });
          }}
          className="h-10 px-4 rounded-xl border border-border font-bold flex items-center gap-1 disabled:opacity-40"
        >
          <ChevronLeft className="h-4 w-4" /> Trước
        </button>
        <span className="font-mono font-bold">
          {pageIdx + 1} / {totalPages}
        </span>
        <button
          type="button"
          disabled={pageIdx >= totalPages - 1}
          onClick={() => {
            setPageIdx((p) => Math.min(totalPages - 1, p + 1));
            window.scrollTo({ top: 0, behavior: "smooth" });
          }}
          className="h-10 px-4 rounded-xl bg-primary text-primary-foreground font-bold flex items-center gap-1 disabled:opacity-40"
        >
          Tiếp <ChevronRight className="h-4 w-4" />
        </button>
      </div>

      {saveModal && (
        <QuickSaveWordModal
          initialWord={saveModal.word}
          initialIpa={saveModal.ipa}
          initialPos={saveModal.pos}
          initialMeaning={saveModal.meaning}
          initialExample={saveModal.example}
          sourceQuestionId={saveModal.qid}
          onClose={() => setSaveModal(null)}
        />
      )}
    </div>
  );
}
