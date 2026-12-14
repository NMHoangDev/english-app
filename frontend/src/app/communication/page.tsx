"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import {
  Award,
  BookOpen,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Code2,
  Eye,
  EyeOff,
  Globe,
  Headphones,
  Lightbulb,
  MessageSquare,
  Mic,
  MicOff,
  Play,
  RotateCcw,
  Search,
  Sparkles,
  Square,
  Target,
  Volume2,
  Zap,
} from "lucide-react";
import { acquireAudioLock, playStudySfx, releaseAudioLock } from "@/components/SoundscapeProvider";
import {
  apiFetch,
  CommunicationTopicDetail,
  CommunicationTopicSummary,
  playAudioUrl,
  ReflexEvalResult,
} from "@/lib/api";

interface TopicsResponse {
  total: number;
  matched: number;
  life_count: number;
  it_count: number;
  total_phrases: number;
  total_patterns: number;
  items: CommunicationTopicSummary[];
}

type StudioMode = "patterns" | "reflex" | "dialogue";

export default function CommunicationStudioPage() {
  const [category, setCategory] = useState<"all" | "life" | "it">("all");
  const [search, setSearch] = useState("");
  const [topicsData, setTopicsData] = useState<TopicsResponse | null>(null);
  const [activeSlug, setActiveSlug] = useState("");
  const [topicDetail, setTopicDetail] = useState<CommunicationTopicDetail | null>(null);
  const [loadingTopic, setLoadingTopic] = useState(false);
  const [mode, setMode] = useState<StudioMode>("patterns");
  const [mobilePickerOpen, setMobilePickerOpen] = useState(false);

  // Reflex drill state
  const [reflexIdx, setReflexIdx] = useState(0);
  const [showReflexAnswer, setShowReflexAnswer] = useState(false);
  const [showReflexHintVi, setShowReflexHintVi] = useState(true);
  const [masteredIds, setMasteredIds] = useState<Record<string, boolean>>({});

  // Dialogue shadowing state
  const [playingDialogueIdx, setPlayingDialogueIdx] = useState<number | null>(null);
  const [showDialogueEn, setShowDialogueEn] = useState(true);
  const [showDialogueVi, setShowDialogueVi] = useState(true);
  const dialogueAbortRef = useRef(false);
  const dialogueAudioRef = useRef<HTMLAudioElement | null>(null);

  // Shared Whisper AI Mic Recording state (keyed by target item id)
  const [recordingKey, setRecordingKey] = useState<string | null>(null);
  const [evaluatingKey, setEvaluatingKey] = useState<string | null>(null);
  const [recordSeconds, setRecordSeconds] = useState(0);
  const [micError, setMicError] = useState("");
  const [evalByKey, setEvalByKey] = useState<Record<string, ReflexEvalResult>>({});
  const [recordedUrlByKey, setRecordedUrlByKey] = useState<Record<string, string>>({});

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);
  const initQuerySlugRef = useRef<string>("");

  const stopDialogueSequence = useCallback(() => {
    dialogueAbortRef.current = true;
    if (dialogueAudioRef.current) {
      dialogueAudioRef.current.pause();
      dialogueAudioRef.current = null;
    }
    releaseAudioLock("comm_dialogue_seq");
    setPlayingDialogueIdx(null);
  }, []);

  const loadTopics = useCallback((cat: "all" | "life" | "it", q: string) => {
    const params = new URLSearchParams();
    if (cat !== "all") params.set("category", cat);
    if (q.trim()) params.set("search", q.trim());
    const qs = params.toString() ? `?${params.toString()}` : "";
    apiFetch<TopicsResponse>(`/api/communication/topics${qs}`)
      .then((res) => {
        setTopicsData(res);
        setActiveSlug((prev) => {
          if (initQuerySlugRef.current && res.items.some((it) => it.slug === initQuerySlugRef.current)) {
            const target = initQuerySlugRef.current;
            initQuerySlugRef.current = "";
            return target;
          }
          if (prev && res.items.some((it) => it.slug === prev)) return prev;
          return res.items[0]?.slug || "";
        });
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      const t = sp.get("topic") || "";
      const m = sp.get("mode") || "";
      const c = sp.get("category") || "";
      if (t) {
        initQuerySlugRef.current = t;
        setActiveSlug(t);
      }
      if (m === "patterns" || m === "reflex" || m === "dialogue") setMode(m);
      if (c === "life" || c === "it") setCategory(c);
    }
  }, []);

  useEffect(() => {
    if (!search.trim()) {
      loadTopics(category, "");
      return;
    }
    const t = setTimeout(() => {
      loadTopics(category, search);
    }, 150);
    return () => clearTimeout(t);
  }, [category, search, loadTopics]);

  useEffect(() => {
    if (!activeSlug) return;
    stopDialogueSequence();
    setLoadingTopic(true);
    apiFetch<CommunicationTopicDetail>(`/api/communication/topics/${activeSlug}`)
      .then((detail) => {
        setTopicDetail(detail);
        setReflexIdx(0);
        setShowReflexAnswer(false);
        setMicError("");
        if (typeof window !== "undefined") {
          const url = new URL(window.location.href);
          url.searchParams.set("topic", detail.slug);
          url.searchParams.set("mode", mode);
          window.history.replaceState({}, "", url.toString());
        }
      })
      .catch(() => {})
      .finally(() => setLoadingTopic(false));
  }, [activeSlug, stopDialogueSequence]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (!activeSlug || typeof window === "undefined") return;
    const url = new URL(window.location.href);
    url.searchParams.set("topic", activeSlug);
    url.searchParams.set("mode", mode);
    window.history.replaceState({}, "", url.toString());
  }, [mode, activeSlug]);

  useEffect(() => {
    if (!recordingKey) return;
    const id = setInterval(() => setRecordSeconds((s) => s + 1), 1000);
    return () => clearInterval(id);
  }, [recordingKey]);

  useEffect(() => {
    return () => {
      stopDialogueSequence();
      releaseAudioLock("comm_mic");
      releaseAudioLock("comm_playback");
    };
  }, [stopDialogueSequence]);

  const startMicFor = async (itemKey: string, targetText: string, keyword: string, evalMode: string) => {
    stopDialogueSequence();
    setMicError("");
    try {
      acquireAudioLock("comm_mic");
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) chunksRef.current.push(ev.data);
      };
      recorder.onstop = async () => {
        releaseAudioLock("comm_mic");
        stream.getTracks().forEach((tr) => tr.stop());
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType || "audio/webm" });
        const blobUrl = URL.createObjectURL(blob);
        setRecordedUrlByKey((prev) => ({ ...prev, [itemKey]: blobUrl }));
        setEvaluatingKey(itemKey);
        try {
          const fd = new FormData();
          fd.append("audio", blob, "reflex.webm");
          fd.append("target_text", targetText);
          fd.append("keyword", keyword);
          fd.append("mode", evalMode);
          const res = await fetch("/api/communication/evaluate-reflex", { method: "POST", body: fd });
          if (!res.ok) throw new Error(await res.text());
          const data = (await res.json()) as ReflexEvalResult;
          setEvalByKey((prev) => ({ ...prev, [itemKey]: data }));
          if (data.keyword_hit && data.word_accuracy >= 65) {
            playStudySfx("milestone");
            setMasteredIds((prev) => ({ ...prev, [itemKey]: true }));
          } else {
            playStudySfx(data.word_accuracy >= 50 ? "correct" : "wrong");
          }
          if (evalMode === "reflex") {
            setShowReflexAnswer(true);
          }
        } catch (err) {
          setMicError(err instanceof Error ? err.message : "Lỗi chấm phản xạ giọng nói");
        } finally {
          setEvaluatingKey(null);
        }
      };
      recorder.start();
      mediaRecorderRef.current = recorder;
      setRecordSeconds(0);
      setRecordingKey(itemKey);
    } catch {
      releaseAudioLock("comm_mic");
      setMicError("Cần cấp quyền Micro trên trình duyệt để luyện nói phản xạ.");
    }
  };

  const stopMic = () => {
    if (mediaRecorderRef.current && recordingKey) {
      mediaRecorderRef.current.stop();
      setRecordingKey(null);
    }
  };

  const playFullDialogue = async () => {
    if (!topicDetail || topicDetail.dialogue.length === 0) return;
    if (playingDialogueIdx !== null) {
      stopDialogueSequence();
      return;
    }
    dialogueAbortRef.current = false;
    acquireAudioLock("comm_dialogue_seq");
    for (let i = 0; i < topicDetail.dialogue.length; i++) {
      if (dialogueAbortRef.current) break;
      const turn = topicDetail.dialogue[i];
      const url = turn.audio_url || `/api/audio/tts?text=${encodeURIComponent(turn.en)}&voice=US_F`;
      setPlayingDialogueIdx(i);
      await new Promise<void>((resolve) => {
        const audio = new Audio(url);
        dialogueAudioRef.current = audio;
        const done = () => resolve();
        audio.addEventListener("ended", done, { once: true });
        audio.addEventListener("error", done, { once: true });
        void audio.play().catch(done);
      });
      if (dialogueAbortRef.current) break;
      await new Promise((r) => setTimeout(r, 380));
    }
    releaseAudioLock("comm_dialogue_seq");
    dialogueAudioRef.current = null;
    setPlayingDialogueIdx(null);
  };

  const phrases = topicDetail?.all_phrases || [];
  const currentReflex = phrases[reflexIdx] || null;
  const reflexKey = currentReflex ? `reflex_${currentReflex.id}` : "";
  const reflexMasteredCount = phrases.filter((p) => masteredIds[`reflex_${p.id}`]).length;

  const renderEvalBox = (itemKey: string) => {
    const res = evalByKey[itemKey];
    const recUrl = recordedUrlByKey[itemKey];
    if (!res && !recUrl) return null;
    return (
      <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/5 p-3.5 space-y-2.5 mt-2.5">
        {recUrl && (
          <audio
            controls
            src={recUrl}
            onPlay={() => acquireAudioLock("comm_playback")}
            onPause={() => releaseAudioLock("comm_playback")}
            onEnded={() => releaseAudioLock("comm_playback")}
            className="w-full h-9"
          />
        )}
        {res && (
          <>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-1.5 text-xs font-extrabold">
                <Award className="h-4 w-4 text-emerald-600" />
                Kết quả AI Whisper
              </div>
              <div className="flex flex-wrap gap-1.5 text-[11px] font-extrabold">
                {res.keyword && (
                  <span
                    className={`px-2.5 py-1 rounded-lg ${
                      res.keyword_hit
                        ? "bg-emerald-600 text-white"
                        : "bg-amber-500/20 text-amber-800 dark:text-amber-200"
                    }`}
                  >
                    {res.keyword_hit ? `✓ Trúng từ khóa` : `Chưa rõ từ khóa`}
                  </span>
                )}
                <span className="px-2.5 py-1 rounded-lg bg-card border border-border">
                  {res.word_accuracy}% chuẩn
                </span>
                <span className="px-2.5 py-1 rounded-lg bg-card border border-border">
                  {res.wpm} WPM
                </span>
              </div>
            </div>
            <div className="rounded-xl bg-card border border-border px-3 py-2 text-xs">
              <span className="font-bold text-muted-foreground">AI nghe được: </span>
              <span className="font-semibold">{res.transcript_spoken || "—"}</span>
            </div>
            {res.word_diff.length > 0 && (
              <div className="flex flex-wrap gap-1">
                {res.word_diff.map((w, i) => (
                  <span
                    key={i}
                    className={`px-2 py-0.5 rounded-md text-[11px] font-bold ${
                      w.status === "correct"
                        ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300"
                        : w.status === "mismatch"
                        ? "bg-amber-500/20 text-amber-800 dark:text-amber-200"
                        : "bg-red-500/15 text-red-700 dark:text-red-300 line-through"
                    }`}
                  >
                    {w.word}
                  </span>
                ))}
              </div>
            )}
            <p className="text-xs font-medium text-foreground/90">{res.reflex_tip_vi}</p>
          </>
        )}
      </div>
    );
  };

  return (
    <div className="space-y-5 pb-12">
      {/* Header Banner */}
      <section className="rounded-3xl border border-border bg-gradient-to-br from-blue-600/12 via-card to-indigo-500/10 p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="flex items-start gap-3.5">
            <div className="h-12 w-12 rounded-2xl bg-blue-600 text-white flex items-center justify-center shadow-md shrink-0">
              <MessageSquare className="h-6 w-6" />
            </div>
            <div>
              <h1 className="text-2xl sm:text-3xl font-black tracking-tight">
                Studio Giao Tiếp Cuộc Sống &amp; IT
              </h1>
              <p className="text-xs sm:text-sm text-muted-foreground mt-1">
                {topicsData
                  ? `${topicsData.total} chủ đề thực chiến (${topicsData.life_count} Cuộc sống · ${topicsData.it_count} IT) · ${topicsData.total_phrases} từ khóa · ${topicsData.total_patterns} mẫu câu phản xạ`
                  : "24 chủ đề · 288 từ khóa · 864 mẫu câu thông dụng · Chấm phản xạ nói Whisper AI"}
              </p>
            </div>
          </div>

          <Link
            href="/today"
            className="h-10 px-4 rounded-xl border border-emerald-500/40 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 text-xs font-extrabold inline-flex items-center gap-1.5 hover:bg-emerald-500/20"
          >
            <Target className="h-4 w-4" /> Lịch 4 ca · 15h Ôn TOEIC
          </Link>
        </div>

        {/* 3 Ca giao tiếp trong ngày */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs">
          <div className="rounded-2xl border border-blue-500/25 bg-card/80 px-3.5 py-2.5 flex items-center gap-2.5">
            <span className="font-black text-blue-600 dark:text-blue-400 shrink-0">07:00 Sáng</span>
            <span className="text-muted-foreground">Nạp từ khóa &amp; mẫu câu theo chủ đề</span>
          </div>
          <div className="rounded-2xl border border-amber-500/25 bg-card/80 px-3.5 py-2.5 flex items-center gap-2.5">
            <span className="font-black text-amber-600 dark:text-amber-400 shrink-0">12:00 Trưa</span>
            <span className="text-muted-foreground">Bật nói phản xạ Micro AI &amp; Shadowing</span>
          </div>
          <div className="rounded-2xl border border-purple-500/25 bg-card/80 px-3.5 py-2.5 flex items-center gap-2.5">
            <span className="font-black text-purple-600 dark:text-purple-400 shrink-0">22:00 Tối</span>
            <span className="text-muted-foreground">Nghe hội thoại &amp; chốt phản xạ trước ngủ</span>
          </div>
        </div>

        {/* Bộ lọc danh mục + Tìm kiếm */}
        <div className="flex flex-col sm:flex-row gap-2.5">
          <div className="flex flex-wrap gap-1.5">
            {[
              { id: "all", label: `Tất cả (${topicsData?.total ?? 24})`, icon: Sparkles },
              { id: "life", label: `Cuộc sống (${topicsData?.life_count ?? 12})`, icon: Globe },
              { id: "it", label: `IT & Tech (${topicsData?.it_count ?? 12})`, icon: Code2 },
            ].map((item) => {
              const Icon = item.icon;
              const active = category === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setCategory(item.id as "all" | "life" | "it")}
                  className={`h-10 px-3.5 rounded-xl text-xs font-extrabold flex items-center gap-1.5 border transition-colors ${
                    active
                      ? "bg-primary text-primary-foreground border-primary shadow-sm"
                      : "bg-card border-border text-muted-foreground hover:text-foreground"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  {item.label}
                </button>
              );
            })}
          </div>

          <div className="relative flex-1 min-w-0">
            <Search className="h-4 w-4 text-muted-foreground absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Tìm chủ đề hoặc từ khóa (vd: standup, rollback, coffee, airport)..."
              className="w-full h-10 pl-10 pr-4 rounded-xl border border-border bg-card text-xs font-semibold focus:outline-none focus:ring-2 focus:ring-primary/40"
            />
          </div>
        </div>
      </section>

      {/* Mobile Topic Picker Toggle */}
      <div className="lg:hidden">
        <button
          type="button"
          onClick={() => setMobilePickerOpen((o) => !o)}
          className="w-full rounded-2xl border border-border bg-card px-4 py-3 flex items-center justify-between gap-2 text-left"
        >
          <div className="min-w-0">
            <div className="text-[11px] font-bold uppercase text-primary">
              Đang học chủ đề ({topicsData?.matched ?? 0} chủ đề khớp)
            </div>
            <div className="text-sm font-black truncate">
              {topicDetail ? `${topicDetail.order_index}. ${topicDetail.title_vi}` : "Chọn chủ đề..."}
            </div>
          </div>
          <span className="h-9 px-3 rounded-xl bg-secondary text-xs font-extrabold shrink-0 flex items-center">
            {mobilePickerOpen ? "Đóng" : "Đổi chủ đề"}
          </span>
        </button>

        {mobilePickerOpen && topicsData && (
          <div className="mt-2 rounded-2xl border border-border bg-card p-3 space-y-2 max-h-80 overflow-y-auto">
            {topicsData.items.map((t) => (
              <button
                key={t.slug}
                type="button"
                onClick={() => {
                  setActiveSlug(t.slug);
                  setMobilePickerOpen(false);
                }}
                className={`w-full text-left p-3 rounded-xl border text-xs transition-colors ${
                  activeSlug === t.slug
                    ? "border-primary bg-primary/10"
                    : "border-border bg-background hover:bg-secondary/50"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-extrabold ${
                      t.category === "life"
                        ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300"
                        : "bg-indigo-500/15 text-indigo-700 dark:text-indigo-300"
                    }`}
                  >
                    {t.category === "life" ? "Cuộc sống" : "IT & Tech"}
                  </span>
                  <span className="text-[10px] font-bold text-muted-foreground">
                    {t.phrase_count} từ · {t.pattern_count} câu
                  </span>
                </div>
                <div className="font-extrabold text-sm mt-1">
                  {t.order_index}. {t.title_vi}
                </div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Main Split Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* Desktop Topic Sidebar */}
        <aside className="hidden lg:block lg:col-span-4 rounded-3xl border border-border bg-card p-4 space-y-2.5 max-h-[820px] overflow-y-auto sticky top-6">
          <div className="flex items-center justify-between px-1 pb-1">
            <span className="text-xs font-extrabold uppercase text-muted-foreground">
              Danh sách chủ đề ({topicsData?.matched ?? 0})
            </span>
          </div>
          {topicsData?.items.map((t) => {
            const active = activeSlug === t.slug;
            return (
              <button
                key={t.slug}
                type="button"
                onClick={() => setActiveSlug(t.slug)}
                className={`w-full text-left p-3.5 rounded-2xl border transition-all space-y-1.5 ${
                  active
                    ? "border-primary bg-primary/10 shadow-sm"
                    : "border-border bg-background hover:border-primary/40 hover:bg-secondary/40"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span
                    className={`px-2 py-0.5 rounded-full text-[10px] font-extrabold ${
                      t.category === "life"
                        ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300"
                        : "bg-indigo-500/15 text-indigo-700 dark:text-indigo-300"
                    }`}
                  >
                    {t.category === "life" ? "Cuộc sống" : "IT & Tech"} · {t.level}
                  </span>
                  <span className="text-[10px] font-bold text-muted-foreground">
                    {t.phrase_count} từ · {t.pattern_count} câu
                  </span>
                </div>
                <div className={`font-extrabold text-sm leading-snug ${active ? "text-primary" : ""}`}>
                  {t.order_index}. {t.title_vi}
                </div>
                <div className="text-[11px] text-muted-foreground line-clamp-1">{t.title_en}</div>
                <div className="flex flex-wrap gap-1 pt-0.5">
                  {t.sample_keywords.slice(0, 3).map((kw) => (
                    <span
                      key={kw}
                      className="px-2 py-0.5 rounded-md bg-secondary text-[10px] font-bold text-muted-foreground"
                    >
                      {kw}
                    </span>
                  ))}
                </div>
              </button>
            );
          })}
          {topicsData && topicsData.items.length === 0 && (
            <div className="text-center py-8 text-xs text-muted-foreground">
              Không tìm thấy chủ đề phù hợp với từ khóa “{search}”.
            </div>
          )}
        </aside>

        {/* Active Topic Detail Panel */}
        <section className="lg:col-span-8 space-y-4 min-w-0">
          {loadingTopic || !topicDetail ? (
            <div className="rounded-3xl border border-border bg-card p-10 text-center space-y-2">
              <Sparkles className="h-7 w-7 text-primary mx-auto animate-pulse" />
              <p className="text-sm font-bold text-muted-foreground">Đang tải bộ từ khóa &amp; mẫu câu...</p>
            </div>
          ) : (
            <>
              {/* Topic Info + Mode Tabs */}
              <div className="rounded-3xl border border-border bg-card p-5 sm:p-6 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-extrabold ${
                      topicDetail.category === "life"
                        ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300"
                        : "bg-indigo-500/15 text-indigo-700 dark:text-indigo-300"
                    }`}
                  >
                    {topicDetail.category_label} · {topicDetail.level}
                  </span>
                  <span className="text-xs font-bold text-muted-foreground">
                    {topicDetail.total_phrases} từ khóa · {topicDetail.total_phrases * 3} mẫu câu · {topicDetail.dialogue.length} lượt hội thoại
                  </span>
                </div>

                <div>
                  <h2 className="text-xl sm:text-2xl font-black">{topicDetail.title_vi}</h2>
                  <p className="text-xs font-bold text-primary mt-0.5">{topicDetail.title_en}</p>
                  <p className="text-sm text-muted-foreground mt-2 leading-relaxed">
                    {topicDetail.situation_vi}
                  </p>
                </div>

                {/* 3 Chế độ học */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 pt-1">
                  {[
                    {
                      id: "patterns",
                      label: "Từ khóa & Mẫu câu",
                      sub: `${topicDetail.total_phrases} từ × 3 câu`,
                      icon: BookOpen,
                    },
                    {
                      id: "reflex",
                      label: "Luyện Nói Phản Xạ",
                      sub: "Tình huống → Bật câu AI",
                      icon: Zap,
                    },
                    {
                      id: "dialogue",
                      label: "Hội Thoại & Shadowing",
                      sub: `${topicDetail.dialogue.length} lượt bản xứ`,
                      icon: Headphones,
                    },
                  ].map((tab) => {
                    const Icon = tab.icon;
                    const active = mode === tab.id;
                    return (
                      <button
                        key={tab.id}
                        type="button"
                        onClick={() => {
                          stopDialogueSequence();
                          setMode(tab.id as StudioMode);
                        }}
                        className={`rounded-2xl border p-3 text-left transition-all flex items-center gap-3 ${
                          active
                            ? "bg-primary text-primary-foreground border-primary shadow-md"
                            : "bg-background border-border hover:border-primary/40"
                        }`}
                      >
                        <span
                          className={`h-9 w-9 rounded-xl flex items-center justify-center shrink-0 ${
                            active ? "bg-white/20 text-white" : "bg-secondary text-primary"
                          }`}
                        >
                          <Icon className="h-4 w-4" />
                        </span>
                        <div className="min-w-0">
                          <div className="text-xs font-black truncate">{tab.label}</div>
                          <div
                            className={`text-[10px] truncate ${
                              active ? "text-white/85" : "text-muted-foreground"
                            }`}
                          >
                            {tab.sub}
                          </div>
                        </div>
                      </button>
                    );
                  })}
                </div>

                {micError && (
                  <div className="rounded-xl border border-red-500/30 bg-red-500/10 px-3.5 py-2.5 text-xs font-semibold text-red-700 dark:text-red-300">
                    {micError}
                  </div>
                )}
              </div>

              {/* MODE 1: TỪ KHÓA & MẪU CÂU THÔNG DỤNG */}
              {mode === "patterns" && (
                <div className="space-y-3.5">
                  {phrases.map((p, idx) => (
                    <article
                      key={p.id}
                      className="rounded-3xl border border-border bg-card p-4 sm:p-5 space-y-3.5"
                    >
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div className="space-y-1 min-w-0">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="px-2 py-0.5 rounded-lg bg-primary/10 text-primary text-[11px] font-black">
                              #{idx + 1}
                            </span>
                            <h3 className="text-lg sm:text-xl font-black break-words">{p.keyword}</h3>
                            {p.ipa && (
                              <span className="font-mono text-xs text-muted-foreground">{p.ipa}</span>
                            )}
                            <span className="px-2 py-0.5 rounded-full bg-secondary text-[10px] font-bold text-muted-foreground">
                              {p.pos}
                            </span>
                          </div>
                          <p className="text-sm font-bold text-blue-700 dark:text-blue-300">
                            {p.meaning_vi}
                          </p>
                        </div>

                        <div className="flex items-center gap-1.5 shrink-0">
                          <button
                            type="button"
                            onClick={() => playAudioUrl(p.audio_us_url)}
                            className="h-9 px-3 rounded-xl bg-blue-600/10 text-blue-700 dark:text-blue-300 text-xs font-extrabold inline-flex items-center gap-1 hover:bg-blue-600/20"
                          >
                            <Volume2 className="h-3.5 w-3.5" /> US
                          </button>
                          <button
                            type="button"
                            onClick={() => playAudioUrl(p.audio_uk_url)}
                            className="h-9 px-3 rounded-xl bg-emerald-600/10 text-emerald-700 dark:text-emerald-300 text-xs font-extrabold inline-flex items-center gap-1 hover:bg-emerald-600/20"
                          >
                            <Volume2 className="h-3.5 w-3.5" /> UK
                          </button>
                        </div>
                      </div>

                      {/* 3 Mẫu câu thông dụng gắn với từ khóa */}
                      <div className="space-y-2.5">
                        {p.patterns.map((pat, pIdx) => {
                          const patKey = `pat_${p.id}_${pIdx}`;
                          const isRec = recordingKey === patKey;
                          const isEval = evaluatingKey === patKey;
                          const audioUrl =
                            pat.audio_url ||
                            `/api/audio/tts?text=${encodeURIComponent(pat.en)}&voice=US_F`;
                          return (
                            <div
                              key={patKey}
                              className="rounded-2xl border border-border bg-background p-3.5 space-y-2"
                            >
                              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-2.5">
                                <div className="space-y-0.5 min-w-0">
                                  <div className="text-sm font-bold leading-relaxed">
                                    “{pat.en}”
                                  </div>
                                  <div className="text-xs text-muted-foreground">{pat.vi}</div>
                                </div>
                                <div className="flex items-center gap-1.5 shrink-0">
                                  <button
                                    type="button"
                                    onClick={() => playAudioUrl(audioUrl)}
                                    className="h-9 px-3 rounded-xl border border-border bg-card hover:bg-secondary text-xs font-bold inline-flex items-center gap-1"
                                  >
                                    <Volume2 className="h-3.5 w-3.5 text-primary" /> Nghe
                                  </button>
                                  {!isRec ? (
                                    <button
                                      type="button"
                                      disabled={Boolean(recordingKey) || isEval}
                                      onClick={() =>
                                        startMicFor(patKey, pat.en, p.keyword, "pattern")
                                      }
                                      className="h-9 px-3 rounded-xl bg-purple-600/10 text-purple-700 dark:text-purple-300 border border-purple-500/30 hover:bg-purple-600/20 text-xs font-bold inline-flex items-center gap-1 disabled:opacity-40"
                                    >
                                      <Mic className="h-3.5 w-3.5" />
                                      {isEval ? "Đang chấm..." : "Nói thử"}
                                    </button>
                                  ) : (
                                    <button
                                      type="button"
                                      onClick={stopMic}
                                      className="h-9 px-3 rounded-xl bg-red-600 text-white text-xs font-bold inline-flex items-center gap-1 animate-pulse"
                                    >
                                      <MicOff className="h-3.5 w-3.5" /> Dừng ({recordSeconds}s)
                                    </button>
                                  )}
                                </div>
                              </div>
                              {renderEvalBox(patKey)}
                            </div>
                          );
                        })}
                      </div>

                      {/* Tình huống phản xạ nhanh mở sang tab Reflex */}
                      <div className="rounded-2xl bg-amber-500/8 border border-amber-500/25 px-3.5 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
                        <div className="min-w-0">
                          <span className="font-extrabold text-amber-700 dark:text-amber-300">
                            ⚡ Phản xạ:
                          </span>{" "}
                          <span className="font-medium">{p.reflex_prompt_vi}</span>
                        </div>
                        <button
                          type="button"
                          onClick={() => {
                            setReflexIdx(idx);
                            setShowReflexAnswer(false);
                            setMode("reflex");
                          }}
                          className="h-8 px-3 rounded-lg bg-amber-500 text-white text-[11px] font-extrabold shrink-0 hover:opacity-90"
                        >
                          Tập phản xạ câu này →
                        </button>
                      </div>
                    </article>
                  ))}
                </div>
              )}

              {/* MODE 2: LUYỆN NÓI PHẢN XẠ TỐC ĐỘ (REFLEX DRILL) */}
              {mode === "reflex" && currentReflex && (
                <div className="rounded-3xl border border-border bg-card p-5 sm:p-6 space-y-5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="px-3 py-1 rounded-full bg-amber-500/15 text-amber-700 dark:text-amber-300 text-xs font-black">
                        Tình huống {reflexIdx + 1} / {phrases.length}
                      </span>
                      <span className="text-xs font-bold text-emerald-700 dark:text-emerald-300">
                        Đã đạt: {reflexMasteredCount}/{phrases.length}
                      </span>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setReflexIdx(0);
                        setShowReflexAnswer(false);
                      }}
                      className="h-8 px-3 rounded-lg border border-border text-xs font-bold inline-flex items-center gap-1 hover:bg-secondary"
                    >
                      <RotateCcw className="h-3.5 w-3.5" /> Từ đầu
                    </button>
                  </div>

                  {/* Progress bar */}
                  <div className="w-full h-2 rounded-full bg-secondary overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-amber-500 via-blue-600 to-emerald-500 transition-all duration-300"
                      style={{
                        width: `${Math.round(((reflexIdx + 1) / Math.max(1, phrases.length)) * 100)}%`,
                      }}
                    />
                  </div>

                  {/* Prompt Tình huống Tiếng Việt + Từ khóa bắt buộc */}
                  <div className="rounded-3xl border-2 border-amber-500/35 bg-gradient-to-br from-amber-500/10 via-background to-blue-500/5 p-5 sm:p-6 space-y-4">
                    <div className="text-xs font-extrabold uppercase tracking-wide text-amber-700 dark:text-amber-300 flex items-center gap-1.5">
                      <Zap className="h-4 w-4" /> Hãy nói ngay bằng tiếng Anh (không nhìn đáp án trước!)
                    </div>
                    <p className="text-lg sm:text-xl font-black leading-snug">
                      {currentReflex.reflex_prompt_vi}
                    </p>

                    <div className="flex flex-wrap items-center gap-2.5 pt-1">
                      <span className="px-3.5 py-2 rounded-2xl bg-primary text-primary-foreground text-sm font-black shadow-sm">
                        Từ khóa: {currentReflex.keyword}
                      </span>
                      {currentReflex.ipa && (
                        <span className="font-mono text-xs text-muted-foreground">
                          {currentReflex.ipa}
                        </span>
                      )}
                      <button
                        type="button"
                        onClick={() => playAudioUrl(currentReflex.audio_us_url)}
                        className="h-9 px-3 rounded-xl border border-border bg-card text-xs font-bold inline-flex items-center gap-1 hover:bg-secondary"
                      >
                        <Volume2 className="h-3.5 w-3.5 text-primary" /> Nghe từ khóa
                      </button>
                      <button
                        type="button"
                        onClick={() => setShowReflexHintVi((v) => !v)}
                        className="h-9 px-3 rounded-xl border border-border bg-card text-xs font-bold inline-flex items-center gap-1 hover:bg-secondary"
                      >
                        {showReflexHintVi ? (
                          <>
                            <EyeOff className="h-3.5 w-3.5" /> Ẩn nghĩa
                          </>
                        ) : (
                          <>
                            <Eye className="h-3.5 w-3.5" /> Gợi ý nghĩa
                          </>
                        )}
                      </button>
                    </div>

                    {showReflexHintVi && (
                      <div className="text-xs font-semibold text-muted-foreground">
                        Nghĩa từ khóa: <span className="text-foreground font-bold">{currentReflex.meaning_vi}</span>
                      </div>
                    )}
                  </div>

                  {/* Nút Micro AI Phản Xạ */}
                  <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-purple-500/30 bg-purple-500/5 p-4">
                    <div className="text-xs font-bold">
                      {recordingKey === reflexKey
                        ? `Đang thu phản xạ (${recordSeconds}s)... Hãy nói to rõ cả câu!`
                        : evaluatingKey === reflexKey
                        ? "AI Whisper đang chấm độ chính xác & kiểm tra từ khóa..."
                        : "Bước 1: Bấm Micro và bật câu tiếng Anh ngay trong 3 giây"}
                    </div>

                    <div className="flex flex-wrap gap-2">
                      {recordingKey !== reflexKey ? (
                        <button
                          type="button"
                          disabled={Boolean(recordingKey) || evaluatingKey === reflexKey}
                          onClick={() =>
                            startMicFor(
                              reflexKey,
                              currentReflex.reflex_answer_en,
                              currentReflex.keyword,
                              "reflex"
                            )
                          }
                          className="h-12 px-5 rounded-2xl bg-purple-600 text-white text-sm font-black inline-flex items-center gap-2 shadow-md hover:opacity-90 disabled:opacity-40"
                        >
                          <Mic className="h-5 w-5" /> Bấm Nói Phản Xạ
                        </button>
                      ) : (
                        <button
                          type="button"
                          onClick={stopMic}
                          className="h-12 px-5 rounded-2xl bg-red-600 text-white text-sm font-black inline-flex items-center gap-2 animate-pulse"
                        >
                          <MicOff className="h-5 w-5" /> Dừng &amp; Chấm AI ({recordSeconds}s)
                        </button>
                      )}

                      <button
                        type="button"
                        onClick={() => setShowReflexAnswer((s) => !s)}
                        className="h-12 px-4 rounded-2xl border border-border bg-card text-xs font-extrabold inline-flex items-center gap-1.5 hover:bg-secondary"
                      >
                        <Eye className="h-4 w-4 text-primary" />
                        {showReflexAnswer ? "Ẩn câu mẫu" : "Xem câu mẫu & Nghe"}
                      </button>
                    </div>
                  </div>

                  {renderEvalBox(reflexKey)}

                  {/* Đáp án câu chuẩn + Câu hỏi tiếp nối */}
                  {showReflexAnswer && (
                    <div className="rounded-2xl border border-emerald-500/35 bg-emerald-500/5 p-4 sm:p-5 space-y-3.5">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="text-xs font-extrabold uppercase text-emerald-700 dark:text-emerald-300 flex items-center gap-1.5">
                          <CheckCircle2 className="h-4 w-4" /> Câu phản xạ chuẩn bản xứ
                        </div>
                        <button
                          type="button"
                          onClick={() => playAudioUrl(currentReflex.reflex_audio_url)}
                          className="h-9 px-3.5 rounded-xl bg-emerald-600 text-white text-xs font-extrabold inline-flex items-center gap-1.5"
                        >
                          <Volume2 className="h-4 w-4" /> Nghe bản xứ đọc
                        </button>
                      </div>
                      <p className="text-base sm:text-lg font-black leading-relaxed">
                        “{currentReflex.reflex_answer_en}”
                      </p>

                      {currentReflex.follow_up_en && (
                        <div className="rounded-xl border border-border bg-card p-3.5 space-y-1.5">
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-[11px] font-extrabold uppercase text-primary">
                              💬 Đối phương có thể hỏi tiếp (tập trả lời thêm 1 câu):
                            </span>
                            <button
                              type="button"
                              onClick={() =>
                                playAudioUrl(
                                  `/api/audio/tts?text=${encodeURIComponent(currentReflex.follow_up_en)}&voice=UK_M`
                                )
                              }
                              className="h-7 px-2.5 rounded-lg bg-secondary text-[11px] font-bold inline-flex items-center gap-1"
                            >
                              <Volume2 className="h-3.5 w-3.5 text-primary" /> Nghe
                            </button>
                          </div>
                          <div className="text-sm font-bold">{currentReflex.follow_up_en}</div>
                          <div className="text-xs text-muted-foreground">{currentReflex.follow_up_vi}</div>
                        </div>
                      )}

                      <div className="pt-1 border-t border-border/60 space-y-1.5">
                        <div className="text-[11px] font-extrabold text-muted-foreground">
                          Các mẫu câu tương tự dùng “{currentReflex.keyword}”:
                        </div>
                        {currentReflex.patterns.map((pat, i) => (
                          <button
                            key={i}
                            type="button"
                            onClick={() =>
                              playAudioUrl(
                                pat.audio_url ||
                                  `/api/audio/tts?text=${encodeURIComponent(pat.en)}&voice=US_F`
                              )
                            }
                            className="w-full text-left rounded-xl bg-card border border-border px-3 py-2 text-xs flex items-center justify-between gap-2 hover:bg-secondary/60"
                          >
                            <span>
                              <span className="font-bold">{pat.en}</span>
                              <span className="text-muted-foreground block">{pat.vi}</span>
                            </span>
                            <Volume2 className="h-3.5 w-3.5 text-primary shrink-0" />
                          </button>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Điều hướng câu phản xạ */}
                  <div className="flex items-center justify-between gap-2 pt-2">
                    <button
                      type="button"
                      disabled={reflexIdx <= 0}
                      onClick={() => {
                        setReflexIdx((i) => Math.max(0, i - 1));
                        setShowReflexAnswer(false);
                      }}
                      className="h-11 px-4 rounded-xl border border-border bg-background text-xs font-extrabold inline-flex items-center gap-1 disabled:opacity-40"
                    >
                      <ChevronLeft className="h-4 w-4" /> Câu trước
                    </button>
                    <div className="flex flex-wrap justify-center gap-1">
                      {phrases.map((p, i) => (
                        <button
                          key={p.id}
                          type="button"
                          onClick={() => {
                            setReflexIdx(i);
                            setShowReflexAnswer(false);
                          }}
                          className={`h-7 w-7 rounded-lg text-[11px] font-extrabold border ${
                            i === reflexIdx
                              ? "bg-primary text-primary-foreground border-primary"
                              : masteredIds[`reflex_${p.id}`]
                              ? "bg-emerald-500/20 text-emerald-700 border-emerald-500/40"
                              : "bg-background border-border text-muted-foreground"
                          }`}
                        >
                          {i + 1}
                        </button>
                      ))}
                    </div>
                    <button
                      type="button"
                      disabled={reflexIdx >= phrases.length - 1}
                      onClick={() => {
                        setReflexIdx((i) => Math.min(phrases.length - 1, i + 1));
                        setShowReflexAnswer(false);
                      }}
                      className="h-11 px-4 rounded-xl bg-primary text-primary-foreground text-xs font-extrabold inline-flex items-center gap-1 disabled:opacity-40"
                    >
                      Câu tiếp <ChevronRight className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              )}

              {/* MODE 3: HỘI THOẠI THỰC TẾ & SHADOWING */}
              {mode === "dialogue" && (
                <div className="rounded-3xl border border-border bg-card p-5 sm:p-6 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <button
                      type="button"
                      onClick={playFullDialogue}
                      className={`h-11 px-5 rounded-2xl text-xs sm:text-sm font-black inline-flex items-center gap-2 shadow-sm ${
                        playingDialogueIdx !== null
                          ? "bg-red-600 text-white"
                          : "bg-emerald-600 text-white hover:opacity-90"
                      }`}
                    >
                      {playingDialogueIdx !== null ? (
                        <>
                          <Square className="h-4 w-4" /> Dừng phát hội thoại
                        </>
                      ) : (
                        <>
                          <Play className="h-4 w-4" /> Phát cả đoạn hội thoại ({topicDetail.dialogue.length} lượt)
                        </>
                      )}
                    </button>

                    <div className="flex flex-wrap gap-1.5">
                      <button
                        type="button"
                        onClick={() => setShowDialogueEn((v) => !v)}
                        className="h-9 px-3 rounded-xl border border-border text-xs font-bold inline-flex items-center gap-1 hover:bg-secondary"
                      >
                        {showDialogueEn ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                        {showDialogueEn ? "Ẩn chữ EN (Nghe chay)" : "Hiện chữ EN"}
                      </button>
                      <button
                        type="button"
                        onClick={() => setShowDialogueVi((v) => !v)}
                        className="h-9 px-3 rounded-xl border border-border text-xs font-bold inline-flex items-center gap-1 hover:bg-secondary"
                      >
                        {showDialogueVi ? "Ẩn dịch VI" : "Hiện dịch VI"}
                      </button>
                    </div>
                  </div>

                  <div className="space-y-3">
                    {topicDetail.dialogue.map((turn, idx) => {
                      const dKey = `dlg_${topicDetail.slug}_${idx}`;
                      const isPlaying = playingDialogueIdx === idx;
                      const isRec = recordingKey === dKey;
                      const isEval = evaluatingKey === dKey;
                      const isSpeakerA = idx % 2 === 0;
                      const turnAudio =
                        turn.audio_url ||
                        `/api/audio/tts?text=${encodeURIComponent(turn.en)}&voice=${turn.voice || (isSpeakerA ? "US_M" : "US_F")}`;
                      return (
                        <div
                          key={dKey}
                          className={`rounded-2xl border p-4 space-y-2 transition-all ${
                            isPlaying
                              ? "border-emerald-500 bg-emerald-500/10 ring-2 ring-emerald-500/20"
                              : isSpeakerA
                              ? "border-blue-500/25 bg-blue-500/5"
                              : "border-border bg-background"
                          }`}
                        >
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="text-xs font-black text-primary">
                              {turn.speaker} {isPlaying ? "· 🔊 Đang nói..." : ""}
                            </span>
                            <div className="flex items-center gap-1.5">
                              <button
                                type="button"
                                onClick={() => {
                                  stopDialogueSequence();
                                  playAudioUrl(turnAudio);
                                }}
                                className="h-8 px-3 rounded-xl border border-border bg-card text-xs font-bold inline-flex items-center gap-1 hover:bg-secondary"
                              >
                                <Volume2 className="h-3.5 w-3.5 text-primary" /> Nghe
                              </button>
                              {!isRec ? (
                                <button
                                  type="button"
                                  disabled={Boolean(recordingKey) || isEval}
                                  onClick={() => startMicFor(dKey, turn.en, "", "shadowing")}
                                  className="h-8 px-3 rounded-xl bg-purple-600/10 text-purple-700 dark:text-purple-300 border border-purple-500/30 text-xs font-bold inline-flex items-center gap-1 disabled:opacity-40"
                                >
                                  <Mic className="h-3.5 w-3.5" />
                                  {isEval ? "Đang chấm..." : "Nhại giọng"}
                                </button>
                              ) : (
                                <button
                                  type="button"
                                  onClick={stopMic}
                                  className="h-8 px-3 rounded-xl bg-red-600 text-white text-xs font-bold inline-flex items-center gap-1 animate-pulse"
                                >
                                  <MicOff className="h-3.5 w-3.5" /> Dừng ({recordSeconds}s)
                                </button>
                              )}
                            </div>
                          </div>

                          {showDialogueEn ? (
                            <p className="text-sm sm:text-base font-bold leading-relaxed">
                              {turn.en}
                            </p>
                          ) : (
                            <p className="text-xs italic text-muted-foreground">
                              (Đang ẩn chữ tiếng Anh — hãy bấm Nghe để luyện bắt âm tự nhiên)
                            </p>
                          )}

                          {showDialogueVi && (
                            <p className="text-xs text-muted-foreground">{turn.vi}</p>
                          )}

                          {renderEvalBox(dKey)}
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Mẹo thực chiến giao tiếp */}
              <div className="rounded-3xl border border-blue-500/25 bg-blue-500/8 p-4 sm:p-5 flex items-start gap-3">
                <Lightbulb className="h-5 w-5 text-blue-600 dark:text-blue-400 shrink-0 mt-0.5" />
                <div className="space-y-1 text-xs sm:text-sm">
                  <div className="font-black text-blue-700 dark:text-blue-300">
                    Mẹo phản xạ giao tiếp tự nhiên cho chủ đề này
                  </div>
                  <p className="leading-relaxed text-foreground/90">{topicDetail.speaking_tips_vi}</p>
                </div>
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
