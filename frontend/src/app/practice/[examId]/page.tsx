"use client";

import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import {
  ArrowLeft,
  BookmarkPlus,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  Flag,
  Send,
  Volume2,
  XCircle,
} from "lucide-react";
import { AudioPlayer } from "@/components/AudioPlayer";
import { QuickSaveWordModal } from "@/components/QuickSaveWordModal";
import { apiFetch, ExamSummary, playAudioUrl, QuestionItem } from "@/lib/api";

interface SubmitResult {
  attempt: {
    id: string;
    exam_title: string;
    listening_correct: number;
    listening_total: number;
    reading_correct: number;
    reading_total: number;
    listening_score: number;
    reading_score: number;
    total_score: number;
    part_breakdown: Record<string, { correct: number; total: number }>;
  };
  questions: QuestionItem[];
}

export default function ExamRoomPage() {
  const params = useParams<{ examId: string }>();
  const searchParams = useSearchParams();
  const modeParam = searchParams.get("mode") || "exam";
  const attemptIdParam = searchParams.get("attemptId") || "";

  const [exam, setExam] = useState<ExamSummary | null>(null);
  const [questions, setQuestions] = useState<QuestionItem[]>([]);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [selected, setSelected] = useState<Record<string, string>>({});
  const [flagged, setFlagged] = useState<Record<string, boolean>>({});
  const [checkedNow, setCheckedNow] = useState<Record<string, boolean>>({});
  const [partFilter, setPartFilter] = useState<number | "ALL">("ALL");
  const [secondsLeft, setSecondsLeft] = useState(0);
  const [elapsed, setElapsed] = useState(0);
  const [submitted, setSubmitted] = useState<SubmitResult | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [saveModalData, setSaveModalData] = useState<{
    word: string;
    ipa?: string;
    pos?: string;
    meaning?: string;
    example?: string;
    qid?: string;
  } | null>(null);
  const [showSummary, setShowSummary] = useState(false);

  useEffect(() => {
    if (!params.examId) return;
    if (attemptIdParam) {
      apiFetch<SubmitResult>(`/api/attempts/${attemptIdParam}`)
        .then((res) => {
          setSubmitted(res);
          setQuestions(res.questions);
          const sel: Record<string, string> = {};
          res.questions.forEach((q) => {
            if (q.selected_option) sel[q.id] = q.selected_option;
          });
          setSelected(sel);
          setShowSummary(true);
        })
        .catch(() => {});
      return;
    }

    apiFetch<{ exam: ExamSummary; questions: QuestionItem[] }>(`/api/exams/${params.examId}`)
      .then((res) => {
        setExam(res.exam);
        setQuestions(res.questions);
        setSecondsLeft(res.exam.duration_minutes * 60);
      })
      .catch(() => {});
  }, [params.examId, attemptIdParam]);

  useEffect(() => {
    if (submitted || !exam) return;
    const timer = setInterval(() => {
      setElapsed((e) => e + 1);
      setSecondsLeft((s) => (s > 0 ? s - 1 : 0));
    }, 1000);
    return () => clearInterval(timer);
  }, [submitted, exam]);

  const partsAvailable = useMemo(() => {
    return Array.from(new Set(questions.map((q) => q.part))).sort((a, b) => a - b);
  }, [questions]);

  const visibleQuestions = useMemo(() => {
    if (partFilter === "ALL") return questions;
    return questions.filter((q) => q.part === partFilter);
  }, [questions, partFilter]);

  const activeQ = visibleQuestions[currentIdx] || visibleQuestions[0];

  const handleSelectOption = (qid: string, opt: string) => {
    if (submitted) return;
    setSelected((prev) => ({ ...prev, [qid]: opt }));
    if (modeParam === "practice") {
      setCheckedNow((prev) => ({ ...prev, [qid]: true }));
    }
  };

  const handleSubmit = async () => {
    if (!exam || submitting) return;
    setSubmitting(true);
    try {
      const answers = questions.map((q) => ({
        question_id: q.id,
        selected_option: selected[q.id] || "",
        flagged: Boolean(flagged[q.id]),
      }));
      const res = await apiFetch<SubmitResult>(`/api/exams/${exam.id}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mode: modeParam,
          elapsed_seconds: elapsed,
          answers,
        }),
      });
      setSubmitted(res);
      setQuestions(res.questions);
      setShowSummary(true);
    } finally {
      setSubmitting(false);
    }
  };

  const formatClock = (sec: number) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${m}:${s < 10 ? "0" : ""}${s}`;
  };

  const handleQuickLookupSelection = () => {
    const selText = window.getSelection()?.toString().trim() || "";
    const clean = selText.replace(/[^a-zA-Z\s-]/g, "").trim();
    if (clean && clean.split(/\s+/).length <= 3 && activeQ) {
      setSaveModalData({
        word: clean.toLowerCase(),
        meaning: "",
        example: activeQ.prompt.replace("______", clean),
        qid: activeQ.id,
      });
    }
  };

  if (!activeQ && !submitted) {
    return <div className="p-10 text-center text-sm font-semibold text-muted-foreground">Đang tải...</div>;
  }

  const revealExplanation = Boolean(submitted || (modeParam === "practice" && activeQ && checkedNow[activeQ.id]));
  const answeredCount = Object.values(selected).filter(Boolean).length;

  return (
    <div className="space-y-4">
      {/* Compact Header */}
      <div className="rounded-2xl border border-border bg-card p-3.5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3 min-w-0">
          <Link href="/practice" title="Quay lại" className="h-10 w-10 rounded-xl border border-border hover:bg-secondary flex items-center justify-center shrink-0">
            <ArrowLeft className="h-5 w-5" />
          </Link>
          <div className="min-w-0">
            <h1 className="font-extrabold text-base truncate">{exam?.title || submitted?.attempt.exam_title}</h1>
            <div className="text-xs font-semibold text-muted-foreground">
              {answeredCount}/{questions.length} câu
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleQuickLookupSelection}
            title="Lưu từ đang bôi đen vào SRS"
            className="h-10 px-3 rounded-xl border border-border bg-secondary/50 text-xs font-bold flex items-center gap-1.5 hover:bg-secondary"
          >
            <BookmarkPlus className="h-4 w-4 text-primary" />
            <span className="hidden sm:inline">Lưu từ</span>
          </button>

          {!submitted && (
            <div className="h-10 px-3.5 rounded-xl bg-secondary font-mono text-sm font-black flex items-center gap-1.5">
              <Clock className="h-4 w-4 text-primary" />
              {formatClock(secondsLeft)}
            </div>
          )}

          {submitted ? (
            <button
              type="button"
              onClick={() => setShowSummary((v) => !v)}
              className="h-10 px-4 rounded-xl bg-emerald-600 text-white text-sm font-bold"
            >
              {submitted.attempt.total_score} / 990
            </button>
          ) : (
            <button
              type="button"
              onClick={handleSubmit}
              disabled={submitting}
              className="h-10 px-4 rounded-xl bg-primary text-primary-foreground text-sm font-bold flex items-center gap-1.5 hover:opacity-90"
            >
              <Send className="h-4 w-4" />
              <span>{submitting ? "..." : "Nộp bài"}</span>
            </button>
          )}
        </div>
      </div>

      {/* Post-Submit ETS Score Card */}
      {submitted && showSummary && (
        <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/5 p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="text-xs font-bold uppercase text-emerald-600">ĐIỂM ETS TOEIC</div>
              <div className="text-4xl font-black mt-0.5">
                {submitted.attempt.total_score} <span className="text-base font-bold text-muted-foreground">/ 990</span>
              </div>
            </div>
            <div className="flex gap-3">
              {submitted.attempt.listening_total > 0 && (
                <div className="rounded-xl bg-card border border-border px-4 py-2 text-center">
                  <div className="text-xs text-muted-foreground">Listening</div>
                  <div className="font-black text-xl text-blue-600">{submitted.attempt.listening_score}</div>
                </div>
              )}
              {submitted.attempt.reading_total > 0 && (
                <div className="rounded-xl bg-card border border-border px-4 py-2 text-center">
                  <div className="text-xs text-muted-foreground">Reading</div>
                  <div className="font-black text-xl text-emerald-600">{submitted.attempt.reading_score}</div>
                </div>
              )}
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2">
            {Object.entries(submitted.attempt.part_breakdown || {}).map(([pName, st]) => {
              const pct = st.total > 0 ? Math.round((st.correct / st.total) * 100) : 0;
              return (
                <div key={pName} className="rounded-xl bg-card border border-border p-2.5 text-center text-xs">
                  <div className="font-bold">{pName}</div>
                  <div className="text-muted-foreground font-semibold">{st.correct}/{st.total} ({pct}%)</div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Part Tabs */}
      <div className="flex flex-wrap gap-1.5">
        <button
          type="button"
          onClick={() => {
            setPartFilter("ALL");
            setCurrentIdx(0);
          }}
          className={`h-9 px-3.5 rounded-xl text-xs font-bold border ${
            partFilter === "ALL" ? "bg-primary text-primary-foreground border-primary" : "bg-card border-border"
          }`}
        >
          Tất cả ({questions.length})
        </button>
        {partsAvailable.map((p) => (
          <button
            key={p}
            type="button"
            onClick={() => {
              setPartFilter(p);
              setCurrentIdx(0);
            }}
            className={`h-9 px-3.5 rounded-xl text-xs font-bold border ${
              partFilter === p ? "bg-primary text-primary-foreground border-primary" : "bg-card border-border"
            }`}
          >
            {p === 0 ? "Audio Chọn Từ" : `Part ${p}`}
          </button>
        ))}
      </div>

      {/* Main Split-Pane */}
      {activeQ && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          {/* Left Pane */}
          <div className="lg:col-span-6 rounded-2xl border border-border bg-card p-5 space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-extrabold uppercase text-primary">{activeQ.group_title}</span>
              {activeQ.speaker_accents && (
                <span className="text-xs font-bold px-2.5 py-1 rounded-lg bg-secondary">{activeQ.speaker_accents}</span>
              )}
            </div>

            {activeQ.audio_url && (
              <AudioPlayer src={activeQ.audio_url} accentLabel={activeQ.speaker_accents || "Native"} />
            )}

            {activeQ.image_url && (
              <div className="rounded-xl border border-border overflow-hidden bg-white">
                <img src={activeQ.image_url} alt={activeQ.group_title} className="w-full h-auto object-contain" />
              </div>
            )}

            {activeQ.group_passage && (
              <div className="rounded-xl border border-border bg-background p-4 text-sm leading-relaxed whitespace-pre-line max-h-[430px] overflow-y-auto">
                {activeQ.group_passage}
              </div>
            )}

            {revealExplanation && (activeQ.transcript || activeQ.group_passage_vi) && (
              <div className="space-y-2 rounded-xl border border-border bg-secondary/40 p-4 text-xs leading-relaxed">
                {activeQ.transcript && <p className="whitespace-pre-line font-medium">{activeQ.transcript}</p>}
                {(activeQ.transcript_vi || activeQ.group_passage_vi) && (
                  <p className="whitespace-pre-line text-muted-foreground pt-2 border-t border-border">
                    {activeQ.transcript_vi || activeQ.group_passage_vi}
                  </p>
                )}
              </div>
            )}
          </div>

          {/* Right Pane */}
          <div className="lg:col-span-6 space-y-4">
            <div className="rounded-2xl border border-border bg-card p-6 space-y-5">
              <div className="flex items-center justify-between">
                <span className="px-3 py-1 rounded-xl bg-primary/10 text-primary text-sm font-black">
                  Câu {activeQ.question_number}
                </span>
                <button
                  type="button"
                  title="Đánh dấu xem lại"
                  onClick={() => setFlagged((f) => ({ ...f, [activeQ.id]: !f[activeQ.id] }))}
                  className={`h-9 w-9 rounded-xl border flex items-center justify-center ${
                    flagged[activeQ.id] ? "bg-amber-500/15 border-amber-500 text-amber-600" : "border-border text-muted-foreground"
                  }`}
                >
                  <Flag className="h-4 w-4" />
                </button>
              </div>

              <p className="text-lg font-semibold leading-relaxed">{activeQ.prompt}</p>

              <div className="space-y-2.5">
                {Object.entries(activeQ.options).map(([optKey, optText]) => {
                  const isChosen = selected[activeQ.id] === optKey;
                  const isAnswer = activeQ.correct_option === optKey;
                  let btnStyle = "border-border bg-background hover:bg-secondary/60";
                  if (revealExplanation) {
                    if (isAnswer) btnStyle = "border-emerald-500 bg-emerald-500/10 text-emerald-800 dark:text-emerald-200 font-semibold";
                    else if (isChosen) btnStyle = "border-red-500 bg-red-500/10 text-red-800 dark:text-red-200";
                  } else if (isChosen) {
                    btnStyle = "border-primary bg-primary/10 text-primary font-semibold";
                  }

                  return (
                    <button
                      key={optKey}
                      type="button"
                      onClick={() => handleSelectOption(activeQ.id, optKey)}
                      className={`w-full text-left p-4 rounded-2xl border text-base flex items-center justify-between gap-3 transition-all ${btnStyle}`}
                    >
                      <div className="flex items-center gap-3">
                        <span className="h-8 w-8 rounded-full border border-current/25 flex items-center justify-center font-extrabold text-sm shrink-0">
                          {optKey}
                        </span>
                        <span>{optText}</span>
                      </div>
                      {revealExplanation && isAnswer && <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />}
                      {revealExplanation && isChosen && !isAnswer && <XCircle className="h-5 w-5 text-red-600 shrink-0" />}
                    </button>
                  );
                })}
              </div>

              <div className="flex items-center justify-between pt-2">
                <button
                  type="button"
                  disabled={currentIdx <= 0}
                  onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
                  className="h-11 px-4 rounded-xl border border-border text-sm font-bold flex items-center gap-1 disabled:opacity-40"
                >
                  <ChevronLeft className="h-4 w-4" /> Trước
                </button>
                <span className="text-sm font-mono font-bold text-muted-foreground">
                  {currentIdx + 1} / {visibleQuestions.length}
                </span>
                <button
                  type="button"
                  disabled={currentIdx >= visibleQuestions.length - 1}
                  onClick={() => setCurrentIdx((i) => Math.min(visibleQuestions.length - 1, i + 1))}
                  className="h-11 px-4 rounded-xl bg-primary text-primary-foreground text-sm font-bold flex items-center gap-1 disabled:opacity-40"
                >
                  Tiếp <ChevronRight className="h-4 w-4" />
                </button>
              </div>
            </div>

            {/* Explanation Panel */}
            {revealExplanation && (
              <div className="rounded-2xl border border-blue-500/30 bg-blue-500/5 p-5 space-y-3 text-sm">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-extrabold text-primary">
                    Giải thích ngữ pháp & đáp án chuẩn ({activeQ.correct_option})
                  </span>
                  {activeQ.grammar_topic && (
                    <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-primary/15 text-primary">
                      {activeQ.grammar_topic}
                    </span>
                  )}
                </div>

                {activeQ.grammar_formula && (
                  <div className="rounded-xl bg-card border border-border px-3.5 py-2 text-xs font-mono font-semibold">
                    {activeQ.grammar_formula}
                  </div>
                )}

                <p className="text-xs leading-relaxed">{activeQ.explanation_vi}</p>

                {activeQ.distractor_analysis && Object.keys(activeQ.distractor_analysis).length > 0 && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
                    {Object.entries(activeQ.distractor_analysis).map(([k, reason]) => (
                      <div key={k} className="text-xs bg-card rounded-xl px-3 py-2 border border-border">
                        <strong>{k}:</strong> {reason}
                      </div>
                    ))}
                  </div>
                )}

                {activeQ.key_vocab && activeQ.key_vocab.length > 0 && (
                  <div className="flex flex-wrap gap-2 pt-1">
                    {activeQ.key_vocab.map((kv, i) => (
                      <div
                        key={`${kv.word}_${i}`}
                        className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-card border border-border text-xs"
                      >
                        <button
                          type="button"
                          onClick={() =>
                            playAudioUrl(`/api/audio/tts?text=${encodeURIComponent(kv.word)}&voice=US_F`)
                          }
                          className="text-primary"
                        >
                          <Volume2 className="h-4 w-4" />
                        </button>
                        <span className="font-bold">{kv.word}</span>
                        <span className="text-muted-foreground">{kv.meaning_vi}</span>
                        <button
                          type="button"
                          onClick={() =>
                            setSaveModalData({
                              word: kv.word,
                              ipa: kv.ipa || "",
                              pos: kv.pos || "n",
                              meaning: kv.meaning_vi,
                              example: kv.example || "",
                              qid: activeQ.id,
                            })
                          }
                          title="Lưu từ mới"
                          className="text-emerald-600"
                        >
                          <BookmarkPlus className="h-4 w-4" />
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Answer Sheet */}
            <div className="rounded-2xl border border-border bg-card p-4">
              <div className="grid grid-cols-8 sm:grid-cols-10 gap-1.5 max-h-40 overflow-y-auto">
                {visibleQuestions.map((q, idx) => {
                  const ans = selected[q.id];
                  const isCurr = idx === currentIdx;
                  let cls = "bg-secondary/60 text-foreground border-border";
                  if (submitted) {
                    cls = ans === q.correct_option ? "bg-emerald-500 text-white border-emerald-600" : "bg-red-500 text-white border-red-600";
                  } else if (flagged[q.id]) {
                    cls = "bg-amber-400/25 border-amber-500";
                  } else if (ans) {
                    cls = "bg-primary text-primary-foreground border-primary";
                  }
                  return (
                    <button
                      key={q.id}
                      type="button"
                      onClick={() => setCurrentIdx(idx)}
                      className={`h-9 rounded-lg text-xs font-bold border ${cls} ${
                        isCurr ? "ring-2 ring-blue-500" : ""
                      }`}
                    >
                      {q.question_number}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      )}

      {saveModalData && (
        <QuickSaveWordModal
          initialWord={saveModalData.word}
          initialIpa={saveModalData.ipa}
          initialPos={saveModalData.pos}
          initialMeaning={saveModalData.meaning}
          initialExample={saveModalData.example}
          sourceQuestionId={saveModalData.qid}
          onClose={() => setSaveModalData(null)}
        />
      )}
    </div>
  );
}
