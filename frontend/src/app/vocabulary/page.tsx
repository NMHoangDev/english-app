"use client";

import { useEffect, useMemo, useState } from "react";
import {
  Bookmark,
  BookmarkCheck,
  BookOpen,
  CalendarDays,
  CheckCircle2,
  Headphones,
  Layers,
  PenLine,
  Plus,
  RotateCw,
  Search,
  Volume2,
  XCircle,
} from "lucide-react";
import { Flashcard3D } from "@/components/Flashcard3D";
import { QuickSaveWordModal } from "@/components/QuickSaveWordModal";
import { playStudySfx } from "@/components/SoundscapeProvider";
import { apiFetch, playAudioUrl, VocabItem } from "@/lib/api";

interface DayStat {
  day_number: number;
  total_words: number;
  saved_words: number;
}

interface TopicStat {
  topic: string;
  title_vi: string;
  summary_vi: string;
  total_words: number;
  saved_words: number;
  reviewed_words: number;
}

interface VocabRes {
  items: VocabItem[];
  total_matched: number;
  total_library: number;
  topics: string[];
  topic_stats?: TopicStat[];
  day_stats: DayStat[];
  due_count: number;
  saved_count: number;
}

export default function VocabularyPage() {
  const [data, setData] = useState<VocabRes>({
    items: [],
    total_matched: 0,
    total_library: 1540,
    topics: [],
    topic_stats: [],
    day_stats: [],
    due_count: 0,
    saved_count: 0,
  });
  const [mode, setMode] = useState<"plan60" | "topics" | "vault" | "flashcard" | "audio_quiz" | "cloze_quiz">("plan60");
  const [phaseIdx, setPhaseIdx] = useState<0 | 1 | 2 | 3>(0);
  const [selectedDay, setSelectedDay] = useState<number>(1);
  const [savedOnly, setSavedOnly] = useState(false);
  const [topic, setTopic] = useState("ALL");
  const [search, setSearch] = useState("");
  const [showAdd, setShowAdd] = useState(false);
  const [dayBannerMsg, setDayBannerMsg] = useState("");

  const [cardIdx, setCardIdx] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [quizIdx, setQuizIdx] = useState(0);
  const [quizSelected, setQuizSelected] = useState("");

  const load = () => {
    const params = new URLSearchParams();
    params.set("limit", "350");
    if (mode === "plan60") {
      params.set("day", String(selectedDay));
    } else if (mode === "topics") {
      if (topic !== "ALL") params.set("topic", topic);
      if (search.trim()) params.set("search", search.trim());
    } else {
      if (savedOnly) params.set("saved_only", "true");
      if (topic !== "ALL") params.set("topic", topic);
      if (search.trim()) params.set("search", search.trim());
    }
    apiFetch<VocabRes>(`/api/vocab?${params.toString()}`).then(setData).catch(() => {});
  };

  useEffect(() => {
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      const dQ = Number(sp.get("day") || 0);
      const tQ = sp.get("topic") || "";
      const mQ = sp.get("mode") || "";
      if (dQ >= 1 && dQ <= 120) {
        setSelectedDay(dQ);
        setPhaseIdx(Math.min(3, Math.floor((dQ - 1) / 30)) as 0 | 1 | 2 | 3);
      }
      if (tQ) setTopic(tQ);
      if (mQ === "topics" || mQ === "vault" || mQ === "flashcard" || mQ === "audio_quiz" || mQ === "cloze_quiz") {
        setMode(mQ);
      } else if (tQ) {
        setMode("topics");
      }
    }
  }, []);

  useEffect(() => {
    load();
  }, [mode, selectedDay, savedOnly, topic, search]);

  const activePool = useMemo(() => {
    if (mode === "plan60") return data.items;
    return data.items.filter((v) => v.is_saved === 1 || !savedOnly);
  }, [data.items, mode, savedOnly]);

  const duePool = useMemo(() => {
    const now = new Date().toISOString();
    const due = activePool.filter((v) => v.is_saved === 1 && v.next_review_at <= now);
    return due.length > 0 ? due : activePool;
  }, [activePool]);

  const currentCard = duePool[cardIdx] || duePool[0];

  const submitReview = async (quality: number) => {
    if (!currentCard) return;
    playStudySfx(quality >= 4 ? "correct" : "wrong");
    await apiFetch(`/api/vocab/${currentCard.id}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ quality }),
    });
    setFlipped(false);
    setCardIdx((i) => (i + 1 >= duePool.length ? 0 : i + 1));
    load();
  };

  const toggleSave = async (id: string) => {
    await apiFetch(`/api/vocab/${id}/toggle-save`, { method: "POST" });
    load();
  };

  const handleSaveEntireDay = async (day: number) => {
    const res = await apiFetch<{ day: number; updated: number }>(`/api/vocab/save-day/${day}`, { method: "POST" });
    setDayBannerMsg(`Đã lưu ${res.updated} từ Ngày ${day} vào SRS`);
    load();
  };

  const quizPool = activePool.length >= 4 ? activePool : data.items;
  const currentQuizItem = quizPool[quizIdx % Math.max(1, quizPool.length)];
  const quizChoices = useMemo(() => {
    if (!currentQuizItem || quizPool.length < 4) return [];
    const others = quizPool.filter((x) => x.id !== currentQuizItem.id).slice(0, 3);
    return [currentQuizItem, ...others].sort((a, b) => a.word.localeCompare(b.word));
  }, [currentQuizItem, quizPool]);

  const renderWordCard = (v: VocabItem) => (
    <div key={v.id} className="rounded-2xl border border-border bg-card p-5 flex flex-col justify-between gap-4 hover:border-primary/40 transition-colors">
      <div className="space-y-2">
        <div className="flex items-start justify-between gap-2">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="font-black text-xl tracking-tight">{v.word}</h3>
              <span className="text-[11px] font-bold px-2 py-0.5 rounded-lg bg-secondary">{v.pos}</span>
            </div>
            {v.ipa && <div className="text-xs font-mono text-muted-foreground mt-0.5">{v.ipa}</div>}
          </div>
          <button
            type="button"
            onClick={() => toggleSave(v.id)}
            title={v.is_saved ? "Đã lưu SRS" : "Lưu SRS"}
            className={`h-9 w-9 rounded-xl border flex items-center justify-center shrink-0 ${
              v.is_saved ? "border-amber-500/40 bg-amber-500/10 text-amber-600" : "border-border text-muted-foreground"
            }`}
          >
            {v.is_saved ? <BookmarkCheck className="h-4 w-4" /> : <Bookmark className="h-4 w-4" />}
          </button>
        </div>

        <div className="text-base font-bold text-primary">{v.meaning_vi}</div>
        {v.example_en && <p className="text-xs text-muted-foreground leading-relaxed">{v.example_en}</p>}
      </div>

      <div className="flex items-center justify-between pt-3 border-t border-border">
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => playAudioUrl(v.audio_us_url)}
            className="h-9 px-3 rounded-xl bg-blue-500/10 text-blue-700 dark:text-blue-300 text-xs font-bold flex items-center gap-1"
          >
            <Volume2 className="h-4 w-4" /> US
          </button>
          <button
            type="button"
            onClick={() => playAudioUrl(v.audio_uk_url)}
            className="h-9 px-3 rounded-xl bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 text-xs font-bold flex items-center gap-1"
          >
            <Volume2 className="h-4 w-4" /> UK
          </button>
        </div>
        <span className="text-[11px] font-bold text-muted-foreground">N{v.day_number || 1}</span>
      </div>
    </div>
  );

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-border bg-card p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="h-12 w-12 rounded-2xl bg-amber-500/15 text-amber-600 flex items-center justify-center shrink-0">
            <BookOpen className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-black">Kho {data.total_library.toLocaleString("vi-VN")} Từ Vựng 120 Ngày</h1>
            <p className="text-xs font-bold text-muted-foreground">
              120 Ngày liên tiếp · Cần ôn: <span className="text-primary">{data.due_count}</span>
            </p>
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          {[
            ["plan60", "120 Ngày", CalendarDays],
            ["topics", `Chủ đề (${data.topic_stats?.length || 12})`, BookOpen],
            ["vault", "Tra cứu", Search],
            ["flashcard", "Flashcard", Layers],
            ["audio_quiz", "Nghe chọn từ", Headphones],
            ["cloze_quiz", "Điền câu", PenLine],
          ].map(([m, label, IconComp]) => {
            const Icon = IconComp as typeof BookOpen;
            return (
              <button
                key={String(m)}
                type="button"
                onClick={() => {
                  setMode(m as typeof mode);
                  setFlipped(false);
                  setQuizSelected("");
                }}
                className={`h-10 px-3.5 rounded-xl text-xs font-bold border flex items-center gap-1.5 ${
                  mode === m ? "bg-primary text-primary-foreground border-primary" : "bg-background border-border"
                }`}
              >
                <Icon className="h-4 w-4" />
                {String(label)}
              </button>
            );
          })}
          <button
            type="button"
            onClick={() => setShowAdd(true)}
            title="Thêm từ mới"
            className="h-10 w-10 rounded-xl bg-emerald-600 text-white flex items-center justify-center"
          >
            <Plus className="h-5 w-5" />
          </button>
        </div>
      </div>

      {dayBannerMsg && (
        <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/10 p-3.5 text-sm font-bold text-emerald-700 dark:text-emerald-300">
          {dayBannerMsg}
        </div>
      )}

      {mode === "plan60" && (
        <div className="space-y-4">
          <div className="rounded-2xl border border-border bg-card p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="font-extrabold text-sm flex items-center gap-2">
                <CalendarDays className="h-5 w-5 text-primary" />
                Chọn Ngày Học (N1 → N120)
              </div>
              <div className="flex flex-wrap gap-1.5">
                {[
                  [0, "N1–30 (GĐ1)"],
                  [1, "N31–60 (GĐ2)"],
                  [2, "N61–90 (GĐ3)"],
                  [3, "N91–120 (GĐ4)"],
                ].map(([pIdx, lbl]) => (
                  <button
                    key={String(pIdx)}
                    type="button"
                    onClick={() => {
                      const nextP = Number(pIdx) as 0 | 1 | 2 | 3;
                      setPhaseIdx(nextP);
                      const firstDay = nextP * 30 + 1;
                      if (selectedDay < firstDay || selectedDay > firstDay + 29) {
                        setSelectedDay(firstDay);
                      }
                    }}
                    className={`h-8 px-2.5 rounded-lg text-[11px] font-extrabold border ${
                      phaseIdx === pIdx
                        ? "bg-primary/15 border-primary text-primary"
                        : "border-border bg-background text-muted-foreground"
                    }`}
                  >
                    {String(lbl)}
                  </button>
                ))}
              </div>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => handleSaveEntireDay(selectedDay)}
                  className="h-10 px-4 rounded-xl bg-primary text-primary-foreground text-xs font-bold"
                >
                  + Lưu Ngày {selectedDay}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setCardIdx(0);
                    setMode("flashcard");
                  }}
                  className="h-10 px-4 rounded-xl border border-border bg-secondary text-xs font-bold flex items-center gap-1.5"
                >
                  <Layers className="h-4 w-4" /> Ôn Flashcard SM-2
                </button>
              </div>
            </div>

            <div className="grid grid-cols-6 sm:grid-cols-10 lg:grid-cols-15 gap-1.5">
              {Array.from({ length: 30 }, (_, i) => phaseIdx * 30 + i + 1).map((day) => {
                const st = data.day_stats.find((d) => d.day_number === day);
                const allSaved = st && st.total_words > 0 && st.saved_words >= st.total_words;
                return (
                  <button
                    key={day}
                    type="button"
                    onClick={() => {
                      setSelectedDay(day);
                      setDayBannerMsg("");
                    }}
                    className={`h-9 rounded-xl border text-xs font-extrabold transition-colors ${
                      selectedDay === day
                        ? "bg-primary text-primary-foreground border-primary ring-2 ring-blue-500/30"
                        : allSaved
                        ? "bg-emerald-500/15 border-emerald-500/40 text-emerald-700 dark:text-emerald-300"
                        : "bg-background border-border hover:bg-secondary"
                    }`}
                  >
                    N{day}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="text-sm font-extrabold">
            Danh sách từ vựng Ngày {selectedDay} ({data.items.length} từ)
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {data.items.map(renderWordCard)}
          </div>
        </div>
      )}

      {mode === "topics" && (
        <div className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {(data.topic_stats || []).map((ts) => {
              const active = topic === ts.topic;
              return (
                <button
                  key={ts.topic}
                  type="button"
                  onClick={() => {
                    setTopic(active ? "ALL" : ts.topic);
                    setCardIdx(0);
                    setQuizIdx(0);
                  }}
                  className={`rounded-2xl border p-4 text-left transition-all space-y-1.5 ${
                    active
                      ? "border-primary bg-primary/10 ring-2 ring-blue-500/20"
                      : "border-border bg-card hover:border-primary/40"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="px-2.5 py-0.5 rounded-full bg-amber-500/15 text-amber-700 dark:text-amber-300 text-[11px] font-extrabold">
                      {ts.total_words} từ
                    </span>
                    <span className="text-[11px] font-bold text-muted-foreground">
                      Đã lưu: {ts.saved_words}
                    </span>
                  </div>
                  <div className="font-black text-sm">{ts.topic}</div>
                  <div className="text-xs font-bold text-primary">{ts.title_vi}</div>
                  {ts.summary_vi && (
                    <div className="text-[11px] text-muted-foreground line-clamp-2">{ts.summary_vi}</div>
                  )}
                </button>
              );
            })}
          </div>

          <div className="rounded-2xl border border-border bg-card p-4 flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="text-sm font-black">
                {topic === "ALL" ? "Tất cả 12 Chủ Đề Cốt Lõi" : `Chủ đề đang chọn: ${topic}`} ({data.total_matched} từ)
              </div>
              <div className="text-xs text-muted-foreground">
                Bấm chọn 1 chủ đề ở trên rồi luyện ngay Flashcard / Nghe chọn từ / Điền câu cho riêng chủ đề đó.
              </div>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => {
                  setCardIdx(0);
                  setFlipped(false);
                  setMode("flashcard");
                }}
                className="h-9 px-3.5 rounded-xl bg-primary text-primary-foreground text-xs font-extrabold inline-flex items-center gap-1.5"
              >
                <Layers className="h-3.5 w-3.5" /> Flashcard chủ đề này
              </button>
              <button
                type="button"
                onClick={() => {
                  setQuizIdx(0);
                  setQuizSelected("");
                  setMode("audio_quiz");
                }}
                className="h-9 px-3.5 rounded-xl border border-border bg-secondary text-xs font-bold inline-flex items-center gap-1.5"
              >
                <Headphones className="h-3.5 w-3.5" /> Nghe chọn từ
              </button>
              <button
                type="button"
                onClick={() => {
                  setQuizIdx(0);
                  setQuizSelected("");
                  setMode("cloze_quiz");
                }}
                className="h-9 px-3.5 rounded-xl border border-border bg-secondary text-xs font-bold inline-flex items-center gap-1.5"
              >
                <PenLine className="h-3.5 w-3.5" /> Điền câu
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {data.items.map(renderWordCard)}
          </div>
        </div>
      )}

      {mode === "vault" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex rounded-xl border border-border p-1 bg-card">
              <button
                type="button"
                onClick={() => setSavedOnly(true)}
                className={`px-3.5 py-2 rounded-lg text-xs font-bold ${savedOnly ? "bg-primary text-primary-foreground" : ""}`}
              >
                Đã lưu ({data.saved_count})
              </button>
              <button
                type="button"
                onClick={() => setSavedOnly(false)}
                className={`px-3.5 py-2 rounded-lg text-xs font-bold ${!savedOnly ? "bg-primary text-primary-foreground" : ""}`}
              >
                {data.total_library.toLocaleString("vi-VN")} từ
              </button>
            </div>

            <div className="relative flex-1 min-w-[200px]">
              <Search className="h-4 w-4 absolute left-3.5 top-3 text-muted-foreground" />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Tìm từ..."
                className="w-full h-10 pl-10 pr-3 rounded-xl border border-border bg-card text-sm"
              />
            </div>

            <select
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              className="h-10 rounded-xl border border-border bg-card px-3 text-xs font-bold"
            >
              <option value="ALL">Mọi chủ đề</option>
              {data.topics.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {data.items.map(renderWordCard)}
          </div>
        </div>
      )}

      {mode === "flashcard" && currentCard && (
        <div className="max-w-xl mx-auto space-y-5">
          <div className="w-full h-2 rounded-full bg-secondary overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-blue-600 to-emerald-500 transition-all duration-300"
              style={{ width: `${Math.round(((cardIdx + 1) / Math.max(1, duePool.length)) * 100)}%` }}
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
            badgeText={`${cardIdx + 1} / ${duePool.length} · N${currentCard.day_number || 1}`}
            flipped={flipped}
            onToggleFlip={() => setFlipped((f) => !f)}
            frontHint="Nhấn vào thẻ để lật"
          />

          <div className="grid grid-cols-4 gap-2">
            {[
              [1, "Quên", "bg-rose-500/15 text-rose-700 border-rose-500/30"],
              [3, "Khó", "bg-amber-500/15 text-amber-700 border-amber-500/30"],
              [4, "Tốt", "bg-blue-500/15 text-blue-700 border-blue-500/30"],
              [5, "Dễ", "bg-emerald-500/15 text-emerald-700 border-emerald-500/30"],
            ].map(([q, label, cls]) => (
              <button
                key={String(q)}
                type="button"
                onClick={() => submitReview(Number(q))}
                className={`h-12 rounded-xl border text-sm font-extrabold hover:scale-[1.02] active:scale-95 transition-transform ${cls}`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
      )}

      {(mode === "audio_quiz" || mode === "cloze_quiz") && currentQuizItem && (
        <div className="max-w-xl mx-auto rounded-3xl border border-border bg-card p-6 space-y-5">
          <div className="flex items-center justify-between text-xs font-bold text-primary">
            <span>{mode === "audio_quiz" ? "NGHE CHỌN TỪ" : "ĐIỀN TỪ VÀO CÂU"}</span>
            <span>{(quizIdx % Math.max(1, quizPool.length)) + 1} / {quizPool.length}</span>
          </div>

          {mode === "audio_quiz" ? (
            <div className="rounded-2xl bg-secondary/50 p-6 text-center space-y-3">
              <button
                type="button"
                onClick={() => playAudioUrl(currentQuizItem.audio_us_url)}
                className="h-14 px-6 rounded-2xl bg-primary text-primary-foreground text-base font-bold inline-flex items-center gap-2"
              >
                <Headphones className="h-5 w-5" /> Phát Audio
              </button>
              <div className="text-sm font-bold">{currentQuizItem.meaning_vi}</div>
            </div>
          ) : (
            <div className="rounded-2xl bg-secondary/50 p-5 text-base font-semibold leading-relaxed">
              {(currentQuizItem.example_en || `Please review the ______ carefully.`).replace(
                new RegExp(currentQuizItem.word, "ig"),
                "______"
              )}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {quizChoices.map((ch) => {
              const isAns = ch.id === currentQuizItem.id;
              const isSel = quizSelected === ch.id;
              let cls = "border-border bg-background hover:bg-secondary/60";
              if (quizSelected) {
                if (isAns) cls = "border-emerald-500 bg-emerald-500/10 text-emerald-700 font-bold";
                else if (isSel) cls = "border-red-500 bg-red-500/10 text-red-700";
              }
              return (
                <button
                  key={ch.id}
                  type="button"
                  onClick={() => {
                    playStudySfx(isAns ? "correct" : "wrong");
                    setQuizSelected(ch.id);
                  }}
                  className={`p-4 rounded-2xl border text-base font-semibold flex items-center justify-between ${cls}`}
                >
                  <span>{ch.word}</span>
                  {quizSelected && isAns && <CheckCircle2 className="h-5 w-5 text-emerald-600" />}
                  {quizSelected && isSel && !isAns && <XCircle className="h-5 w-5 text-red-600" />}
                </button>
              );
            })}
          </div>

          <div className="flex justify-end">
            <button
              type="button"
              onClick={() => {
                setQuizSelected("");
                setQuizIdx((i) => i + 1);
              }}
              className="h-11 px-5 rounded-xl bg-primary text-primary-foreground text-sm font-bold"
            >
              Tiếp →
            </button>
          </div>
        </div>
      )}

      {showAdd && <QuickSaveWordModal onClose={() => setShowAdd(false)} onSaved={() => load()} />}
    </div>
  );
}
