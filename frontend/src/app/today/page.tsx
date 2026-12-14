"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArrowRight,
  BookOpen,
  CalendarDays,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Clock,
  Eye,
  FileCheck2,
  GraduationCap,
  Headphones,
  Mail,
  MessageSquare,
  Mic,
  PenTool,
  RotateCw,
  Sparkles,
  Sun,
  Moon,
  Sunrise,
  Target,
  Volume2,
  XCircle,
  Zap,
} from "lucide-react";
import { AudioPlayer } from "@/components/AudioPlayer";
import { Flashcard3D } from "@/components/Flashcard3D";
import { playStudySfx } from "@/components/SoundscapeProvider";
import {
  apiFetch,
  CommunicationPhrase,
  CommunicationTopicDetail,
  playAudioUrl,
  QuestionItem,
  VocabItem,
} from "@/lib/api";

interface DayCalendarEntry {
  day: number;
  focus_type: string;
  short_label: string;
  title: string;
  vocab_count: number;
}

interface DailyGrammarTheory {
  topic: string;
  summary_vi: string;
  formulas: string[];
  signal_words: string[];
  examples: Array<{ formula?: string; usage_vi?: string; en: string; vi: string }>;
  traps_vi: string;
}

interface TimelineSlot {
  slot: string;
  time: string;
  title: string;
  summary: string;
  target_link?: string;
}

interface AfternoonMission {
  title: string;
  subtitle: string;
  est_minutes: number;
  target_link: string;
  badge: string;
  target_volume?: string;
}

interface AfternoonBlock {
  time: string;
  duration_min: number;
  skill: string;
  title: string;
  target_link: string;
}

interface TodayPlanResponse {
  day_number: number;
  total_days?: number;
  active_day: number;
  date_vn: string;
  phase_name?: string;
  focus_type: string;
  short_label: string;
  focus_title: string;
  focus_subtitle: string;
  listening_goal_note: string;
  daily_communication?: CommunicationTopicDetail | null;
  yesterday_communication_phrases?: CommunicationPhrase[];
  yesterday_vocab: VocabItem[];
  today_vocab: VocabItem[];
  daily_listening: QuestionItem | null;
  quick_word_pick: QuestionItem | null;
  daily_grammar_theory: DailyGrammarTheory | null;
  daily_grammar_questions: QuestionItem[];
  daily_writing?: { id: string; title: string; question_range: string } | null;
  afternoon_mission: AfternoonMission;
  afternoon_blocks?: AfternoonBlock[];
  timeline_slots: TimelineSlot[];
  calendar: DayCalendarEntry[];
}

const FOCUS_COLOR: Record<string, string> = {
  vocab_listen: "bg-blue-500/15 text-blue-700 dark:text-blue-300 border-blue-500/30",
  listening_immersion: "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border-emerald-500/30",
  grammar_reading: "bg-purple-500/15 text-purple-700 dark:text-purple-300 border-purple-500/30",
  review_mock: "bg-amber-500/15 text-amber-700 dark:text-amber-300 border-amber-500/30",
};

const SLOT_ICON: Record<string, typeof Sunrise> = {
  morning: Sunrise,
  noon: Sun,
  afternoon: Target,
  evening: Moon,
};

export default function TodayStudyHubPage() {
  const [plan, setPlan] = useState<TodayPlanResponse | null>(null);
  const [selectedDay, setSelectedDay] = useState<number | null>(null);
  const [deckMode, setDeckMode] = useState<"today" | "yesterday">("today");
  const [cardIdx, setCardIdx] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [showCalendar, setShowCalendar] = useState(false);

  // Listening interactive state
  const [listenPick, setListenPick] = useState("");
  const [showTranscript, setShowTranscript] = useState(false);

  // Evening grammar drill state
  const [grammarAnswers, setGrammarAnswers] = useState<Record<string, string>>({});
  const [showAllGrammarRules, setShowAllGrammarRules] = useState(false);
  const [reviewedStatus, setReviewedStatus] = useState("");
  const [reviewedCount, setReviewedCount] = useState(0);

  const loadPlan = useCallback((dayParam?: number | null) => {
    const qs = dayParam ? `?day=${dayParam}` : "";
    apiFetch<TodayPlanResponse>(`/api/today${qs}`)
      .then((res) => {
        setPlan(res);
        setSelectedDay(res.day_number);
        setCardIdx(0);
        setFlipped(false);
        setListenPick("");
        setShowTranscript(false);
        setGrammarAnswers({});
        setReviewedStatus("");
        if (res.today_vocab.length === 0 && res.yesterday_vocab.length > 0) {
          setDeckMode("yesterday");
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      const dayQ = sp.get("day");
      const slotQ = sp.get("slot");
      if (slotQ === "noon" || slotQ === "evening") {
        // Khi mở từ nhắc ôn buổi trưa/tối và có từ hôm qua, ưu tiên hiện thẻ
        setDeckMode(slotQ === "noon" ? "today" : "today");
      }
      const parsedDay = dayQ ? Number(dayQ) : null;
      loadPlan(parsedDay && parsedDay >= 1 && parsedDay <= 120 ? parsedDay : null);
    } else {
      loadPlan(null);
    }
  }, [loadPlan]);

  const activeDeck = useMemo(() => {
    if (!plan) return [];
    const list = deckMode === "yesterday" ? plan.yesterday_vocab : plan.today_vocab;
    return list.length > 0 ? list : plan.today_vocab;
  }, [plan, deckMode]);

  const currentCard = activeDeck[cardIdx] || null;

  const handleCardReview = async (quality: number) => {
    if (!currentCard) return;
    playStudySfx(quality >= 4 ? "correct" : "wrong");
    try {
      await apiFetch(`/api/vocab/${currentCard.id}/review`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ quality }),
      });
      setReviewedStatus(`Đã lưu ôn tập: ${currentCard.word}`);
      setReviewedCount((c) => {
        const next = c + 1;
        if (next > 0 && next % 5 === 0) playStudySfx("milestone");
        return next;
      });
      setFlipped(false);
      if (cardIdx + 1 < activeDeck.length) {
        setCardIdx((prev) => prev + 1);
      } else if (deckMode === "yesterday" && (plan?.today_vocab.length || 0) > 0) {
        setDeckMode("today");
        setCardIdx(0);
      } else {
        setCardIdx(0);
      }
    } catch {
      // ignore offline error gracefully
    }
  };

  if (!plan) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center space-y-3">
        <Sparkles className="h-8 w-8 text-primary mx-auto animate-pulse" />
        <p className="font-bold text-muted-foreground">Đang chuẩn bị lộ trình hôm nay...</p>
      </div>
    );
  }

  const focusClass = FOCUS_COLOR[plan.focus_type] || FOCUS_COLOR.vocab_listen;
  const listeningQ = plan.daily_listening;

  return (
    <div className="max-w-3xl mx-auto space-y-5 pb-12">
      {/* Header Banner Mobile-First */}
      <section className="rounded-3xl border border-border bg-gradient-to-br from-blue-600/12 via-card to-emerald-500/10 p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full border text-xs font-extrabold ${focusClass}`}>
            <Sparkles className="h-3.5 w-3.5" />
            NGÀY {plan.day_number}/{plan.total_days || 120} · {plan.short_label.toUpperCase()}
          </span>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setShowCalendar((s) => !s)}
              className="h-9 px-3 rounded-xl border border-border bg-card text-xs font-bold flex items-center gap-1.5 hover:bg-secondary"
            >
              <CalendarDays className="h-4 w-4 text-primary" /> 120 Ngày
            </button>
            <Link
              href="/reminders"
              className="h-9 px-3 rounded-xl border border-border bg-card text-xs font-bold flex items-center gap-1.5 hover:bg-secondary"
              title="Cài đặt gửi Email"
            >
              <Mail className="h-4 w-4 text-emerald-600" /> Mail
            </Link>
          </div>
        </div>

        <div>
          {plan.phase_name && (
            <div className="text-xs font-extrabold text-primary mb-1">{plan.phase_name}</div>
          )}
          <h1 className="text-2xl sm:text-3xl font-black tracking-tight">{plan.focus_title}</h1>
          <p className="text-sm text-muted-foreground mt-1">{plan.focus_subtitle}</p>
        </div>

        {/* Điều hướng Ngày 1..120 nhanh trên điện thoại */}
        <div className="flex items-center justify-between gap-2 pt-1">
          <button
            type="button"
            disabled={(selectedDay || 1) <= 1}
            onClick={() => loadPlan(Math.max(1, (selectedDay || 1) - 1))}
            className="h-10 px-3 rounded-xl border border-border bg-card text-xs font-bold flex items-center gap-1 disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" /> Ngày trước
          </button>
          <button
            type="button"
            onClick={() => loadPlan(plan.active_day)}
            className="h-10 px-4 rounded-xl bg-secondary text-xs font-extrabold"
          >
            Hôm nay (N{plan.active_day}) · {plan.date_vn}
          </button>
          <button
            type="button"
            disabled={(selectedDay || 1) >= 120}
            onClick={() => loadPlan(Math.min(120, (selectedDay || 1) + 1))}
            className="h-10 px-3 rounded-xl border border-border bg-card text-xs font-bold flex items-center gap-1 disabled:opacity-40"
          >
            Ngày sau <ChevronRight className="h-4 w-4" />
          </button>
        </div>

        {/* Lịch 120 ngày thu gọn */}
        {showCalendar && (
          <div className="rounded-2xl border border-border bg-card p-3 grid grid-cols-6 sm:grid-cols-10 gap-1.5 max-h-72 overflow-y-auto">
            {plan.calendar.map((c) => (
              <button
                key={c.day}
                type="button"
                onClick={() => {
                  loadPlan(c.day);
                  setShowCalendar(false);
                }}
                title={`Ngày ${c.day}: ${c.title}`}
                className={`p-1.5 rounded-xl border text-center transition-all ${
                  c.day === plan.day_number
                    ? "bg-primary text-primary-foreground border-primary font-black"
                    : "bg-background border-border hover:border-primary/50"
                }`}
              >
                <div className="text-xs font-extrabold">N{c.day}</div>
                <div className="text-[9px] truncate opacity-80">{c.short_label}</div>
              </button>
            ))}
          </div>
        )}
      </section>

      {/* Lịch 4 khung giờ trong ngày (07:00 / 12:00 / 15:00 / 22:00) */}
      <section className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
        {plan.timeline_slots.map((s) => {
          const Icon = SLOT_ICON[s.slot] || Clock;
          const isToeic = s.slot === "afternoon";
          const cardCls = `rounded-2xl border p-3.5 space-y-1 transition-all block hover:border-primary/60 ${
            isToeic
              ? "border-emerald-500/40 bg-emerald-500/8"
              : "border-border bg-card"
          }`;
          const inner = (
            <>
              <div className={`flex items-center justify-between text-xs font-extrabold ${isToeic ? "text-emerald-700 dark:text-emerald-300" : "text-primary"}`}>
                <span className="flex items-center gap-1">
                  <Icon className="h-3.5 w-3.5" /> {s.time}
                </span>
              </div>
              <div className="text-xs font-bold line-clamp-1">{s.title}</div>
              <div className="text-[11px] text-muted-foreground line-clamp-2">{s.summary}</div>
            </>
          );
          return s.target_link ? (
            <Link key={s.slot} href={s.target_link} className={cardCls}>
              {inner}
            </Link>
          ) : (
            <div key={s.slot} className={cardCls}>
              {inner}
            </div>
          );
        })}
      </section>

      {/* BLOCK 0: GIAO TIẾP CUỘC SỐNG / IT HÔM NAY (07:00 · 12:00 · 22:00) */}
      {plan.daily_communication && (
        <section className="rounded-3xl border-2 border-blue-500/35 bg-gradient-to-br from-blue-600/10 via-card to-indigo-500/10 p-5 sm:p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-600 text-white text-xs font-extrabold">
              <MessageSquare className="h-3.5 w-3.5" />
              07h · 12h · 22h · {plan.daily_communication.category_label.toUpperCase()}
            </span>
            <Link
              href={plan.daily_communication.target_link}
              className="text-xs font-extrabold text-primary hover:underline"
            >
              Mở trọn bộ {plan.daily_communication.total_phrases} từ khóa &amp; {plan.daily_communication.total_phrases * 3} mẫu câu →
            </Link>
          </div>

          <div>
            <h2 className="text-xl sm:text-2xl font-black">{plan.daily_communication.title_vi}</h2>
            <p className="text-xs sm:text-sm text-muted-foreground mt-1">
              {plan.daily_communication.situation_vi}
            </p>
          </div>

          {/* 4 từ khóa trọng tâm + mẫu câu thông dụng ứng với từ khóa */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {plan.daily_communication.focus_phrases.slice(0, 4).map((cp) => {
              const firstPat = cp.patterns?.[0];
              return (
                <div
                  key={cp.id}
                  className="rounded-2xl border border-border bg-card p-3.5 space-y-2 flex flex-col justify-between"
                >
                  <div className="space-y-1">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <div className="font-black text-sm">{cp.keyword}</div>
                        {cp.ipa && <div className="font-mono text-[11px] text-muted-foreground">{cp.ipa}</div>}
                      </div>
                      <button
                        type="button"
                        onClick={() => playAudioUrl(cp.audio_us_url)}
                        title="Nghe từ khóa"
                        className="h-8 w-8 rounded-lg bg-blue-600/10 text-blue-700 dark:text-blue-300 flex items-center justify-center shrink-0 hover:bg-blue-600/20"
                      >
                        <Volume2 className="h-4 w-4" />
                      </button>
                    </div>
                    <div className="text-xs font-bold text-blue-700 dark:text-blue-300">{cp.meaning_vi}</div>
                    {firstPat && (
                      <button
                        type="button"
                        onClick={() =>
                          playAudioUrl(
                            firstPat.audio_url ||
                              `/api/audio/tts?text=${encodeURIComponent(firstPat.en)}&voice=US_F`
                          )
                        }
                        className="w-full text-left rounded-xl bg-secondary/50 hover:bg-secondary p-2 text-xs space-y-0.5 transition-colors"
                      >
                        <div className="font-semibold leading-snug">“{firstPat.en}”</div>
                        <div className="text-[11px] text-muted-foreground">{firstPat.vi}</div>
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          <div className="flex flex-wrap gap-2 pt-1">
            <Link
              href={plan.daily_communication.reflex_link}
              className="h-11 px-5 rounded-2xl bg-blue-600 text-white text-xs sm:text-sm font-black inline-flex items-center gap-2 shadow-md hover:opacity-90"
            >
              <Zap className="h-4 w-4" /> Luyện Nói Phản Xạ (Micro AI)
            </Link>
            <Link
              href={plan.daily_communication.dialogue_link}
              className="h-11 px-4 rounded-2xl border border-border bg-card text-xs sm:text-sm font-bold inline-flex items-center gap-2 hover:bg-secondary"
            >
              <Headphones className="h-4 w-4 text-emerald-600" /> Nghe Hội Thoại &amp; Shadowing
            </Link>
            <Link
              href={plan.daily_communication.target_link}
              className="h-11 px-4 rounded-2xl border border-border bg-card text-xs sm:text-sm font-bold inline-flex items-center gap-2 hover:bg-secondary"
            >
              <BookOpen className="h-4 w-4 text-primary" /> Xem 36 Mẫu Câu
            </Link>
          </div>
        </section>
      )}

      {/* BLOCK 1: THẺ FLASHCARD CÓ AUDIO (HÔM QUA + HÔM NAY) */}
      <section className="rounded-3xl border border-border bg-card p-4 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 font-black text-lg">
            <BookOpen className="h-5 w-5 text-primary" />
            Flashcard Hôm Nay &amp; Hôm Qua
          </div>
          <div className="flex gap-1.5 bg-secondary p-1 rounded-xl">
            <button
              type="button"
              onClick={() => {
                setDeckMode("yesterday");
                setCardIdx(0);
                setFlipped(false);
              }}
              className={`h-8 px-3 rounded-lg text-xs font-extrabold transition-all ${
                deckMode === "yesterday"
                  ? "bg-amber-500 text-white shadow-sm"
                  : "text-muted-foreground"
              }`}
            >
              Ôn hôm qua ({plan.yesterday_vocab.length})
            </button>
            <button
              type="button"
              onClick={() => {
                setDeckMode("today");
                setCardIdx(0);
                setFlipped(false);
              }}
              className={`h-8 px-3 rounded-lg text-xs font-extrabold transition-all ${
                deckMode === "today"
                  ? "bg-primary text-primary-foreground shadow-sm"
                  : "text-muted-foreground"
              }`}
            >
              Mới hôm nay ({plan.today_vocab.length})
            </button>
          </div>
        </div>

        {reviewedStatus && (
          <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/30 px-3 py-2 text-xs font-bold text-emerald-700 dark:text-emerald-300 flex items-center justify-between animate-celebrate">
            <span>{reviewedStatus}</span>
            <span>+{reviewedCount * 10} XP</span>
          </div>
        )}

        {currentCard ? (
          <div className="space-y-4">
            <div className="w-full h-2 rounded-full bg-secondary overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-blue-600 via-indigo-500 to-emerald-500 transition-all duration-300"
                style={{ width: `${Math.round(((cardIdx + 1) / Math.max(1, activeDeck.length)) * 100)}%` }}
              />
            </div>

            <Flashcard3D
              word={currentCard.word}
              ipa={currentCard.ipa}
              pos={currentCard.pos}
              meaningVi={currentCard.meaning_vi}
              exampleEn={currentCard.example_en}
              exampleVi={currentCard.example_vi}
              audioUsUrl={currentCard.audio_us_url}
              audioUkUrl={currentCard.audio_uk_url}
              badgeText={`${cardIdx + 1} / ${activeDeck.length} · ${deckMode === "yesterday" ? "Ôn hôm qua" : `Ngày ${plan.day_number}`}`}
              flipped={flipped}
              onToggleFlip={() => setFlipped((f) => !f)}
              frontHint="Chạm thẻ để lật"
            />

            {/* Nút chấm SM-2 + chuyển thẻ tối ưu ngón tay trên điện thoại */}
            <div className="grid grid-cols-4 gap-2">
              <button
                type="button"
                onClick={() => handleCardReview(1)}
                className="h-12 rounded-xl bg-red-500/10 border border-red-500/30 text-red-600 dark:text-red-400 text-xs font-extrabold hover:scale-[1.02] active:scale-95 transition-transform"
              >
                Quên
              </button>
              <button
                type="button"
                onClick={() => handleCardReview(3)}
                className="h-12 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-700 dark:text-amber-300 text-xs font-extrabold hover:scale-[1.02] active:scale-95 transition-transform"
              >
                Khó
              </button>
              <button
                type="button"
                onClick={() => handleCardReview(4)}
                className="h-12 rounded-xl bg-blue-500/10 border border-blue-500/30 text-blue-700 dark:text-blue-300 text-xs font-extrabold hover:scale-[1.02] active:scale-95 transition-transform"
              >
                Nhớ
              </button>
              <button
                type="button"
                onClick={() => handleCardReview(5)}
                className="h-12 rounded-xl bg-emerald-500/15 border border-emerald-500/40 text-emerald-700 dark:text-emerald-300 text-xs font-extrabold hover:scale-[1.02] active:scale-95 transition-transform"
              >
                Thuộc
              </button>
            </div>
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">Không có từ vựng cho mục này.</p>
        )}
      </section>

      {/* BLOCK 2: AUDIO LUYỆN NGHE MỖI NGÀY */}
      {listeningQ && (
        <section id="listening" className="rounded-3xl border border-border bg-card p-4 sm:p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-black text-lg text-emerald-700 dark:text-emerald-300">
              <Headphones className="h-5 w-5" />
              Audio Luyện Nghe Hôm Nay · Part {listeningQ.part}
            </div>
            <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-700 dark:text-emerald-300">
              {listeningQ.speaker_accents}
            </span>
          </div>

          <p className="text-xs font-semibold text-muted-foreground">{plan.listening_goal_note}</p>

          {listeningQ.image_url && (
            <img
              src={listeningQ.image_url}
              alt="TOEIC Part 1"
              className="w-full max-w-md mx-auto rounded-2xl border border-border"
            />
          )}

          <AudioPlayer src={listeningQ.audio_url} accentLabel={listeningQ.speaker_accents} />

          <p className="font-bold text-base">{listeningQ.prompt}</p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {(["A", "B", "C", "D"] as const).map((optKey) => {
              const optVal = listeningQ.options?.[optKey];
              if (!optVal) return null;
              const picked = listenPick === optKey;
              const isCorrect = listeningQ.correct_option === optKey;
              let cls = "border-border bg-background hover:border-primary/50";
              if (listenPick) {
                if (isCorrect) cls = "border-emerald-500 bg-emerald-500/10";
                else if (picked) cls = "border-red-500 bg-red-500/10";
              }
              return (
                <button
                  key={optKey}
                  type="button"
                  onClick={() => {
                    playStudySfx(isCorrect ? "correct" : "wrong");
                    setListenPick(optKey);
                    setShowTranscript(true);
                  }}
                  className={`rounded-2xl border p-3.5 text-left flex items-center gap-3 transition-all ${cls}`}
                >
                  <span className="h-9 w-9 rounded-full bg-secondary font-black text-sm flex items-center justify-center shrink-0">
                    {optKey}
                  </span>
                  <span className="text-sm font-semibold">{optVal}</span>
                </button>
              );
            })}
          </div>

          <button
            type="button"
            onClick={() => setShowTranscript((s) => !s)}
            className="h-10 px-4 rounded-xl border border-border text-xs font-bold flex items-center gap-1.5"
          >
            <Eye className="h-4 w-4" /> {showTranscript ? "Ẩn Transcript & Giải thích" : "Xem Transcript & Giải thích"}
          </button>

          {showTranscript && (
            <div className="rounded-2xl border border-border bg-secondary/40 p-4 space-y-2 text-sm">
              {listeningQ.transcript && (
                <div>
                  <div className="text-xs font-extrabold uppercase text-muted-foreground">Transcript</div>
                  <p className="font-medium mt-0.5 whitespace-pre-line">{listeningQ.transcript}</p>
                </div>
              )}
              {listeningQ.transcript_vi && (
                <p className="text-xs text-muted-foreground">{listeningQ.transcript_vi}</p>
              )}
              <div className="pt-1 font-bold text-primary">
                Đáp án {listeningQ.correct_option}: {listeningQ.explanation_vi}
              </div>
            </div>
          )}
        </section>
      )}

      {/* BLOCK 3: NHIỆM VỤ THI TOEIC 15:00–17:00 CHIỀU (2 TIẾNG VÀNG · 4 KỸ NĂNG) */}
      <section className="rounded-3xl border-2 border-emerald-500/40 bg-gradient-to-br from-emerald-500/12 via-card to-blue-600/10 p-5 sm:p-6 space-y-4">
        <div className="flex items-center justify-between gap-2">
          <span className="px-3 py-1 rounded-full bg-emerald-600 text-white text-xs font-extrabold">
            15:00–17:00 CHIỀU · {plan.afternoon_mission.badge}
          </span>
          <span className="text-xs font-bold text-muted-foreground flex items-center gap-1">
            <Clock className="h-3.5 w-3.5" /> {plan.afternoon_mission.est_minutes} phút (2 Tiếng)
          </span>
        </div>
        <h2 className="text-xl sm:text-2xl font-black">{plan.afternoon_mission.title}</h2>
        <p className="text-sm text-muted-foreground">{plan.afternoon_mission.subtitle}</p>
        {plan.afternoon_mission.target_volume && (
          <div className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 px-3 py-1.5 text-xs font-extrabold text-emerald-800 dark:text-emerald-200">
            <Target className="h-3.5 w-3.5 shrink-0" />
            Khối lượng mục tiêu &gt; 750: {plan.afternoon_mission.target_volume}
          </div>
        )}

        {plan.afternoon_blocks && plan.afternoon_blocks.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
            {plan.afternoon_blocks.map((blk, i) => (
              <Link
                key={i}
                href={blk.target_link}
                className="rounded-2xl border border-border bg-card hover:border-emerald-500/60 p-3.5 space-y-1 transition-all"
              >
                <div className="flex items-center justify-between text-[11px] font-extrabold text-emerald-700 dark:text-emerald-300">
                  <span>{blk.time}</span>
                  <span>{blk.duration_min}p</span>
                </div>
                <div className="text-[11px] font-bold uppercase text-primary">{blk.skill}</div>
                <div className="text-xs font-bold line-clamp-2">{blk.title}</div>
              </Link>
            ))}
          </div>
        )}

        <div className="flex flex-wrap gap-2.5 pt-1">
          <Link
            href={plan.afternoon_mission.target_link}
            className="h-12 px-6 rounded-2xl bg-emerald-600 text-white text-sm font-black flex items-center gap-2 shadow-md hover:opacity-90"
          >
            <FileCheck2 className="h-4 w-4" /> Bắt Đầu Ca 15h–17h <ArrowRight className="h-4 w-4" />
          </Link>
          <Link
            href="/speaking"
            className="h-12 px-4 rounded-2xl border border-border bg-card text-sm font-bold flex items-center gap-2 hover:bg-secondary"
          >
            <Mic className="h-4 w-4 text-purple-600" /> Nói Q1–11
          </Link>
          <Link
            href="/writing"
            className="h-12 px-4 rounded-2xl border border-border bg-card text-sm font-bold flex items-center gap-2 hover:bg-secondary"
          >
            <PenTool className="h-4 w-4 text-indigo-600" /> Viết Q1–8
          </Link>
        </div>
      </section>

      {/* BLOCK 4: NGỮ PHÁP TRỌNG TÂM & ÔN TỐI 22:00 */}
      {plan.daily_grammar_theory && (
        <section className="rounded-3xl border border-border bg-card p-4 sm:p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-black text-lg text-purple-700 dark:text-purple-300">
              <GraduationCap className="h-5 w-5" />
              Ngữ Pháp Trọng Tâm · {plan.daily_grammar_theory.topic}
            </div>
            <Link
              href={`/grammar?topic=${encodeURIComponent(plan.daily_grammar_theory.topic)}`}
              className="text-xs font-extrabold text-primary hover:underline"
            >
              Mở 200+ câu chuyên đề →
            </Link>
          </div>

          <div className="rounded-2xl bg-purple-500/10 border border-purple-500/25 p-4 space-y-3 text-sm">
            <p className="font-semibold">{plan.daily_grammar_theory.summary_vi}</p>
            <div className="space-y-2.5">
              {(showAllGrammarRules
                ? plan.daily_grammar_theory.examples
                : plan.daily_grammar_theory.examples.slice(0, 4)
              ).map((ex, i) => (
                <div key={i} className="rounded-xl border border-purple-500/20 bg-card p-3 space-y-1.5">
                  <div className="font-mono text-xs font-extrabold text-purple-700 dark:text-purple-300">
                    {ex.formula || plan.daily_grammar_theory?.formulas[i]}
                  </div>
                  {ex.usage_vi && <p className="text-[11px] text-muted-foreground">{ex.usage_vi}</p>}
                  <button
                    type="button"
                    onClick={() =>
                      playAudioUrl(`/api/audio/tts?text=${encodeURIComponent(ex.en)}&voice=US_F`)
                    }
                    className="w-full text-left rounded-lg bg-secondary/60 px-2.5 py-2 text-xs flex items-start justify-between gap-2 hover:bg-secondary"
                  >
                    <div>
                      <div className="font-bold">“{ex.en}”</div>
                      <div className="text-muted-foreground mt-0.5">{ex.vi}</div>
                    </div>
                    <Volume2 className="h-4 w-4 text-primary shrink-0 mt-0.5" />
                  </button>
                </div>
              ))}
            </div>
            {plan.daily_grammar_theory.examples.length > 4 && (
              <button
                type="button"
                onClick={() => setShowAllGrammarRules((v) => !v)}
                className="text-xs font-extrabold text-purple-700 dark:text-purple-300 hover:underline"
              >
                {showAllGrammarRules
                  ? "Thu gọn danh sách công thức"
                  : `Xem trọn bộ ${plan.daily_grammar_theory.examples.length} công thức & ví dụ →`}
              </button>
            )}
            <div className="text-xs text-amber-700 dark:text-amber-300 font-bold pt-1">
              Bẫy 650+: {plan.daily_grammar_theory.traps_vi}
            </div>
          </div>

          <div className="space-y-3">
            {plan.daily_grammar_questions.map((gq, idx) => {
              const picked = grammarAnswers[gq.id] || "";
              return (
                <div key={gq.id} className="rounded-2xl border border-border bg-background p-4 space-y-2.5">
                  <div className="font-bold text-sm">
                    Câu {idx + 1}: {gq.prompt}
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {(["A", "B", "C", "D"] as const).map((k) => {
                      const val = gq.options?.[k];
                      if (!val) return null;
                      const isRight = gq.correct_option === k;
                      let btnCls = "border-border bg-card";
                      if (picked) {
                        if (isRight) btnCls = "border-emerald-500 bg-emerald-500/10";
                        else if (picked === k) btnCls = "border-red-500 bg-red-500/10";
                      }
                      return (
                        <button
                          key={k}
                          type="button"
                          onClick={() => {
                            playStudySfx(isRight ? "correct" : "wrong");
                            setGrammarAnswers((prev) => ({ ...prev, [gq.id]: k }));
                          }}
                          className={`rounded-xl border p-2.5 text-left text-xs font-semibold flex items-center gap-2 ${btnCls}`}
                        >
                          <span className="h-6 w-6 rounded-full bg-secondary font-black flex items-center justify-center shrink-0">
                            {k}
                          </span>
                          <span>{val}</span>
                        </button>
                      );
                    })}
                  </div>
                  {picked && (
                    <div className="text-xs font-bold flex items-start gap-1.5 pt-1 text-primary">
                      {picked === gq.correct_option ? (
                        <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0" />
                      ) : (
                        <XCircle className="h-4 w-4 text-red-500 shrink-0" />
                      )}
                      <span>{gq.explanation_vi}</span>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </section>
      )}
    </div>
  );
}
