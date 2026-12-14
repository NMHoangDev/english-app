"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, Award, CheckCircle2, Clock, Headphones, MessageSquare, Mic, MicOff, Sparkles, Volume2 } from "lucide-react";
import { AudioPlayer } from "@/components/AudioPlayer";
import { acquireAudioLock, playStudySfx, releaseAudioLock } from "@/components/SoundscapeProvider";
import { apiFetch, playAudioUrl } from "@/lib/api";

interface IpaLesson {
  id: string;
  symbol: string;
  category: string;
  title_vi: string;
  mouth_guide_vi: string;
  examples: Array<{ word: string; ipa: string; meaning_vi: string }>;
  audio_us_url: string;
  audio_uk_url: string;
}

interface SpeakingPrompt {
  id: string;
  task_type: string;
  question_range: string;
  title: string;
  prompt_text: string;
  info_card: {
    category?: string;
    heading?: string;
    location?: string;
    rows?: Array<{ time: string; session: string }>;
  };
  image_url: string;
  prep_seconds: number;
  speak_seconds: number;
  sample_answer: string;
  sample_audio_url: string;
  key_phrases: string[];
  grammar_notes_vi: string;
}

const SPEAKING_TEMPLATES: Record<string, { title: string; steps: string[] }> = {
  read_aloud: {
    title: "📋 Khung Đọc Văn Bản Chuẩn ETS (Q1–Q2 · 45s)",
    steps: [
      "Quét nhanh dấu phẩy/chấm và tên riêng, con số trong 45 giây chuẩn bị.",
      "Liệt kê 3 ý: lên giọng 2 ý đầu, xuống giọng ý cuối (A↗, B↗, and C↘).",
      "Bật rõ âm cuối -s / -ed / -t / -d và giữ nhịp đều 120–140 từ/phút.",
    ],
  },
  describe_picture: {
    title: "📋 Khung 4 Bước Mô Tả Ảnh Ăn Điểm (Q3–Q4 · 30s)",
    steps: [
      "1. Tổng quan: 'This picture shows a [nơi chốn] where [ai đang làm gì].'",
      "2. Tiền cảnh: 'In the foreground / center, [người] is V-ing...'",
      "3. Hậu cảnh: 'Behind them / In the background, there is/are...'",
      "4. Cảm nhận chốt: 'Overall, the atmosphere looks calm / busy / productive.'",
    ],
  },
  respond_questions: {
    title: "📋 Khung Trả Lời Câu Hỏi Nhanh (Q5–Q6 15s · Q7 30s)",
    steps: [
      "Q5–6: Trả lời thẳng trọng tâm trong câu đầu + thêm 1 lý do ('because...').",
      "Q7 (30s): 'In my opinion, there are two main reasons. First, ... For example, ... Second, ...'",
    ],
  },
  respond_info: {
    title: "📋 Khung Đọc Bảng Lịch Trình (Q8–Q10)",
    steps: [
      "Q8 (Hỏi giờ/nơi): 'Sure! It takes place on [ngày] at [giờ] in [địa điểm].'",
      "Q9 (Đính chính thông tin sai): 'Actually, I'm afraid there has been a change...'",
      "Q10 (Liệt kê): 'Of course! There are [số] sessions: First, from... Second, from...'",
    ],
  },
  express_opinion: {
    title: "📋 Khung O-R-E-O 60 Giây Đạt 5/5 (Q11)",
    steps: [
      "O (Opinion): 'I strongly believe / agree that ...'",
      "R1 + E (Lý do 1 + Ví dụ): 'First of all, ... For example, in my team, ...'",
      "R2 (Lý do 2): 'Second, ... Although [nhượng bộ], ...'",
      "O (Kết): 'Therefore, ...'",
    ],
  },
  shadowing: {
    title: "📋 Quy Trình Nhại Giọng Shadowing 3 Lượt Chuẩn Bản Xứ",
    steps: [
      "Lượt 1: Nghe trọn đoạn Audio mẫu, chú ý chỗ nối âm & từ nhấn trọng âm.",
      "Lượt 2: Bấm Thu âm và đọc to theo đúng ngữ điệu, không đọc đều đều từng chữ.",
      "Lượt 3: Xem báo cáo AI Whisper các từ màu vàng/đỏ rồi đọc lại đến khi đạt ≥ 85%.",
    ],
  },
};

interface SpeakingEvalResult {
  id: string;
  transcript_spoken: string;
  word_accuracy: number;
  wpm: number;
  duration_sec: number;
  estimated_ets_score: number;
  max_ets_score: number;
  word_diff: Array<{ word: string; status: string; spoken: string }>;
  feedback_vi: string;
}

export default function SpeakingPage() {
  const [tab, setTab] = useState<"ipa" | "shadowing" | "toeic">("ipa");
  const [ipaCat, setIpaCat] = useState<string>("ALL");
  const [shadowCat, setShadowCat] = useState<string>("ALL");
  const [toeicType, setToeicType] = useState<string>("ALL");
  const [ipaLessons, setIpaLessons] = useState<IpaLesson[]>([]);
  const [prompts, setPrompts] = useState<SpeakingPrompt[]>([]);
  const [activePromptId, setActivePromptId] = useState("");
  const [recording, setRecording] = useState(false);
  const [evaluating, setEvaluating] = useState(false);
  const [recordedUrl, setRecordedUrl] = useState("");
  const [evalResult, setEvalResult] = useState<SpeakingEvalResult | null>(null);
  const [micError, setMicError] = useState("");
  const [timerSec, setTimerSec] = useState<number | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const sp = new URLSearchParams(window.location.search);
      const tQ = sp.get("tab");
      const iQ = sp.get("ipa");
      const tyQ = sp.get("type");
      if (tQ === "ipa" || tQ === "shadowing" || tQ === "toeic") setTab(tQ);
      if (iQ) setIpaCat(iQ);
      if (tyQ) setToeicType(tyQ);
    }
    apiFetch<IpaLesson[]>("/api/speaking/ipa").then(setIpaLessons).catch(() => {});
    apiFetch<SpeakingPrompt[]>("/api/speaking/prompts")
      .then((list) => {
        setPrompts(list);
        if (list.length > 0) setActivePromptId(list[0].id);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (timerSec === null || timerSec <= 0) return;
    const t = setTimeout(() => setTimerSec((s) => (s !== null ? s - 1 : null)), 1000);
    return () => clearTimeout(t);
  }, [timerSec]);

  const filteredIpa = ipaLessons.filter((item) => ipaCat === "ALL" || item.category === ipaCat);
  const shadowingAll = prompts.filter((p) => p.task_type === "shadowing");
  const toeicAll = prompts.filter((p) => p.task_type !== "shadowing");
  const filteredPrompts =
    tab === "shadowing"
      ? shadowingAll.filter((p) => {
          if (shadowCat === "ALL") return true;
          const cat = p.info_card?.category || "Công sở";
          if (shadowCat === "IT") return cat.includes("IT");
          if (shadowCat === "LIFE") return cat.includes("Cuộc sống");
          return !cat.includes("IT") && !cat.includes("Cuộc sống");
        })
      : toeicAll.filter((p) => toeicType === "ALL" || p.task_type === toeicType);
  const activePrompt = filteredPrompts.find((p) => p.id === activePromptId) || filteredPrompts[0] || null;

  useEffect(() => {
    if (filteredPrompts.length > 0 && !filteredPrompts.some((p) => p.id === activePromptId)) {
      setActivePromptId(filteredPrompts[0].id);
      setEvalResult(null);
      setRecordedUrl("");
    }
  }, [tab, shadowCat, toeicType, filteredPrompts, activePromptId]);

  const startRecording = async () => {
    if (!activePrompt) return;
    setMicError("");
    setEvalResult(null);
    try {
      acquireAudioLock("speaking_mic");
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) chunksRef.current.push(ev.data);
      };
      recorder.onstop = async () => {
        releaseAudioLock("speaking_mic");
        stream.getTracks().forEach((tr) => tr.stop());
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType || "audio/webm" });
        setRecordedUrl(URL.createObjectURL(blob));
        setEvaluating(true);
        try {
          const fd = new FormData();
          fd.append("prompt_id", activePrompt.id);
          fd.append("audio", blob, "speech.webm");
          const res = await fetch("/api/speaking/evaluate", { method: "POST", body: fd });
          if (!res.ok) throw new Error(await res.text());
          const data = (await res.json()) as SpeakingEvalResult;
          setEvalResult(data);
          playStudySfx(data.estimated_ets_score >= 2 ? "milestone" : "correct");
        } catch (err) {
          setMicError(err instanceof Error ? err.message : "Lỗi chấm phát âm");
        } finally {
          setEvaluating(false);
        }
      };
      recorder.start();
      mediaRecorderRef.current = recorder;
      setRecording(true);
      setTimerSec(activePrompt.speak_seconds);
    } catch {
      releaseAudioLock("speaking_mic");
      setMicError("Cần cấp quyền Micro trên trình duyệt để thu âm.");
    }
  };

  useEffect(() => {
    return () => {
      releaseAudioLock("speaking_mic");
      releaseAudioLock("speaking_playback");
    };
  }, []);

  const stopRecording = () => {
    if (mediaRecorderRef.current && recording) {
      mediaRecorderRef.current.stop();
      setRecording(false);
      setTimerSec(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-border bg-card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="h-12 w-12 rounded-2xl bg-purple-500/15 text-purple-600 flex items-center justify-center shrink-0">
            <Mic className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-black">Studio Luyện Nói & Phát Âm</h1>
            <p className="text-xs font-semibold text-muted-foreground">
              {ipaLessons.length || 20} bài IPA (4 nhóm) · {shadowingAll.length || 12} Shadowing · {toeicAll.length || 23} đề Speaking Q1–11 AI
            </p>
          </div>
        </div>

        <div className="flex rounded-2xl border border-border p-1 bg-secondary/40 gap-1">
          {[
            ["ipa", "IPA", Volume2],
            ["shadowing", "Shadowing", Headphones],
            ["toeic", "Speaking Q1–11", Mic],
          ].map(([k, label, IconComp]) => {
            const Icon = IconComp as typeof Mic;
            return (
              <button
                key={String(k)}
                type="button"
                onClick={() => setTab(k as "ipa" | "shadowing" | "toeic")}
                className={`h-10 px-4 rounded-xl text-xs font-bold flex items-center gap-1.5 transition-colors ${
                  tab === k ? "bg-primary text-primary-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <Icon className="h-4 w-4" />
                {String(label)}
              </button>
            );
          })}
        </div>
      </div>

      <Link
        href="/communication?mode=reflex"
        className="rounded-2xl border border-blue-500/30 bg-gradient-to-r from-blue-600/10 via-card to-indigo-600/10 p-4 flex flex-wrap items-center justify-between gap-3 hover:border-blue-500/60 transition-colors"
      >
        <div className="flex items-center gap-3">
          <span className="h-10 w-10 rounded-xl bg-blue-600/15 text-blue-600 dark:text-blue-400 flex items-center justify-center shrink-0">
            <MessageSquare className="h-5 w-5" />
          </span>
          <div>
            <div className="text-sm font-extrabold">Muốn luyện Nói Phản Xạ Giao Tiếp Cuộc Sống &amp; IT (07h · 12h · 22h)?</div>
            <div className="text-xs text-muted-foreground">
              24 chủ đề · 288 từ khóa · 864 mẫu câu thông dụng &amp; chấm phản xạ AI Whisper
            </div>
          </div>
        </div>
        <span className="h-9 px-3.5 rounded-xl bg-blue-600 text-white text-xs font-extrabold inline-flex items-center gap-1.5">
          Mở Studio Giao Tiếp &amp; IT <ArrowRight className="h-3.5 w-3.5" />
        </span>
      </Link>

      {tab === "ipa" ? (
        <div className="space-y-4">
          <div className="flex flex-wrap gap-2">
            {[
              ["ALL", `Tất cả (${ipaLessons.length})`],
              ["vowel", "Nguyên âm đơn"],
              ["diphthong", "Nguyên âm đôi"],
              ["consonant", "Phụ âm khó"],
              ["minimal_pair", "Cặp âm dễ nhầm"],
            ].map(([k, lbl]) => (
              <button
                key={k}
                type="button"
                onClick={() => setIpaCat(k)}
                className={`h-9 px-3.5 rounded-xl text-xs font-extrabold border transition-colors ${
                  ipaCat === k
                    ? "bg-primary text-primary-foreground border-primary"
                    : "bg-card border-border text-muted-foreground hover:text-foreground"
                }`}
              >
                {lbl}
              </button>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredIpa.map((ipa) => (
            <div key={ipa.id} className="rounded-2xl border border-border bg-card p-6 space-y-4">
              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-3.5">
                  <span className="h-14 min-w-[64px] px-3 rounded-2xl bg-primary/10 text-primary font-mono font-black text-2xl flex items-center justify-center">
                    {ipa.symbol}
                  </span>
                  <div>
                    <h2 className="font-extrabold text-base">{ipa.title_vi}</h2>
                    <span className="text-[11px] font-bold uppercase text-muted-foreground">{ipa.category}</span>
                  </div>
                </div>
                <div className="flex gap-1.5 shrink-0">
                  <button
                    type="button"
                    onClick={() => playAudioUrl(ipa.audio_us_url)}
                    className="h-10 px-3 rounded-xl bg-blue-600/10 text-blue-700 dark:text-blue-300 text-xs font-bold flex items-center gap-1"
                  >
                    <Volume2 className="h-4 w-4" /> US
                  </button>
                  <button
                    type="button"
                    onClick={() => playAudioUrl(ipa.audio_uk_url)}
                    className="h-10 px-3 rounded-xl bg-emerald-600/10 text-emerald-700 dark:text-emerald-300 text-xs font-bold flex items-center gap-1"
                  >
                    <Volume2 className="h-4 w-4" /> UK
                  </button>
                </div>
              </div>

              <p className="text-xs text-muted-foreground bg-secondary/40 rounded-xl p-3 leading-relaxed">
                {ipa.mouth_guide_vi}
              </p>

              <div className="flex flex-wrap gap-2">
                {ipa.examples.map((ex, i) => (
                  <button
                    key={`${ex.word}_${i}`}
                    type="button"
                    onClick={() => playAudioUrl(`/api/audio/tts?text=${encodeURIComponent(ex.word)}&voice=US_F`)}
                    className="px-3 py-2 rounded-xl border border-border bg-background hover:bg-secondary text-xs flex items-center gap-2"
                  >
                    <Volume2 className="h-3.5 w-3.5 text-primary" />
                    <span className="font-bold text-sm">{ex.word}</span>
                    <span className="font-mono text-muted-foreground">{ex.ipa}</span>
                  </button>
                ))}
              </div>
            </div>
          ))}
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          {/* Thanh lọc theo Chủ đề (Shadowing) hoặc Dạng bài (ETS Q1-11) */}
          <div className="flex flex-wrap gap-2">
            {tab === "shadowing"
              ? [
                  ["ALL", `Tất cả Shadowing (${shadowingAll.length})`],
                  ["IT", "IT & Tech"],
                  ["LIFE", "Giao tiếp Đời sống"],
                  ["BIZ", "Công sở & TOEIC"],
                ].map(([k, lbl]) => (
                  <button
                    key={k}
                    type="button"
                    onClick={() => setShadowCat(k)}
                    className={`h-9 px-3.5 rounded-xl text-xs font-extrabold border transition-colors ${
                      shadowCat === k
                        ? "bg-purple-600 text-white border-purple-600"
                        : "bg-card border-border text-muted-foreground hover:text-foreground"
                    }`}
                  >
                    {lbl}
                  </button>
                ))
              : [
                  ["ALL", `Tất cả Q1–11 (${toeicAll.length})`],
                  ["read_aloud", "Q1–2 Đọc văn bản"],
                  ["describe_picture", "Q3–4 Mô tả ảnh"],
                  ["respond_questions", "Q5–7 Trả lời nhanh"],
                  ["respond_info", "Q8–10 Bảng lịch trình"],
                  ["express_opinion", "Q11 Nêu quan điểm"],
                ].map(([k, lbl]) => (
                  <button
                    key={k}
                    type="button"
                    onClick={() => setToeicType(k)}
                    className={`h-9 px-3.5 rounded-xl text-xs font-extrabold border transition-colors ${
                      toeicType === k
                        ? "bg-purple-600 text-white border-purple-600"
                        : "bg-card border-border text-muted-foreground hover:text-foreground"
                    }`}
                  >
                    {lbl}
                  </button>
                ))}
          </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          <div className="lg:col-span-4 rounded-2xl border border-border bg-card p-4 space-y-2 max-h-[650px] overflow-y-auto">
            {filteredPrompts.map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => {
                  setActivePromptId(p.id);
                  setEvalResult(null);
                  setRecordedUrl("");
                }}
                className={`w-full text-left p-3.5 rounded-xl border text-xs transition-colors ${
                  activePrompt?.id === p.id
                    ? "border-primary bg-primary/10 text-primary font-bold"
                    : "border-border bg-background hover:bg-secondary/60"
                }`}
              >
                <div className="font-black">{p.question_range}</div>
                <div className="mt-0.5 line-clamp-1">{p.title}</div>
              </button>
            ))}
          </div>

          {activePrompt && (
            <div className="lg:col-span-8 rounded-2xl border border-border bg-card p-6 space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-xl font-extrabold">{activePrompt.title}</h2>
                <div className="text-xs font-mono font-bold bg-secondary px-3 py-1.5 rounded-xl flex items-center gap-1.5">
                  <Clock className="h-3.5 w-3.5 text-primary" />
                  {activePrompt.prep_seconds}s / {activePrompt.speak_seconds}s
                </div>
              </div>

              {activePrompt.image_url && (
                <div className="rounded-xl border border-border overflow-hidden bg-white max-w-lg">
                  <img src={activePrompt.image_url} alt={activePrompt.title} className="w-full h-auto" />
                </div>
              )}

              {activePrompt.info_card?.rows && (
                <div className="rounded-xl border border-border bg-secondary/40 p-4 space-y-2 text-xs">
                  <div className="font-bold text-sm text-primary">{activePrompt.info_card.heading}</div>
                  <div className="divide-y divide-border pt-1">
                    {activePrompt.info_card.rows.map((r, i) => (
                      <div key={i} className="py-1.5 flex gap-3">
                        <span className="font-mono font-bold w-36 shrink-0">{r.time}</span>
                        <span>{r.session}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {SPEAKING_TEMPLATES[activePrompt.task_type] && (
                <div className="rounded-2xl border border-blue-500/25 bg-blue-500/8 p-4 space-y-1.5 text-xs">
                  <div className="font-black text-blue-700 dark:text-blue-300">
                    {SPEAKING_TEMPLATES[activePrompt.task_type].title}
                  </div>
                  <ul className="space-y-1 text-foreground/90">
                    {SPEAKING_TEMPLATES[activePrompt.task_type].steps.map((st, idx) => (
                      <li key={idx} className="leading-relaxed">• {st}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="rounded-2xl border border-border bg-background p-5 text-base font-semibold leading-relaxed">
                {activePrompt.prompt_text}
              </div>

              <AudioPlayer src={activePrompt.sample_audio_url} accentLabel="Sample" compact />

              <div className="rounded-2xl border border-purple-500/30 bg-purple-500/5 p-5 flex flex-wrap items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  <Sparkles className="h-5 w-5 text-purple-600 shrink-0" />
                  <span className="text-sm font-bold">
                    {recording
                      ? `Đang thu (${timerSec ?? 0}s)...`
                      : evaluating
                      ? "Đang chấm..."
                      : "Thu âm để AI chấm phát âm"}
                  </span>
                </div>

                {!recording ? (
                  <button
                    type="button"
                    disabled={evaluating}
                    onClick={startRecording}
                    className="h-12 px-6 rounded-2xl bg-purple-600 text-white text-sm font-bold flex items-center gap-2 hover:opacity-90 disabled:opacity-50"
                  >
                    <Mic className="h-5 w-5" /> Thu âm
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={stopRecording}
                    className="h-12 px-6 rounded-2xl bg-red-600 text-white text-sm font-bold flex items-center gap-2 animate-pulse"
                  >
                    <MicOff className="h-5 w-5" /> Dừng & Chấm
                  </button>
                )}
              </div>

              {micError && (
                <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-xs text-red-700 dark:text-red-300">
                  {micError}
                </div>
              )}

              {recordedUrl && (
                <audio
                  controls
                  src={recordedUrl}
                  onPlay={() => acquireAudioLock("speaking_playback")}
                  onPause={() => releaseAudioLock("speaking_playback")}
                  onEnded={() => releaseAudioLock("speaking_playback")}
                  className="w-full h-10"
                />
              )}

              {evalResult && (
                <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/5 p-5 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div className="flex items-center gap-2 font-extrabold text-base">
                      <Award className="h-5 w-5 text-emerald-600" /> Kết quả AI
                    </div>
                    <div className="flex gap-2 text-xs font-bold">
                      <span className="px-3 py-1.5 rounded-xl bg-card border border-border">{evalResult.word_accuracy}%</span>
                      <span className="px-3 py-1.5 rounded-xl bg-card border border-border">{evalResult.wpm} WPM</span>
                      <span className="px-3 py-1.5 rounded-xl bg-emerald-600 text-white">
                        {evalResult.estimated_ets_score}/{evalResult.max_ets_score}
                      </span>
                    </div>
                  </div>

                  <p className="text-sm bg-card border border-border rounded-xl p-3">{evalResult.transcript_spoken || "—"}</p>

                  {evalResult.word_diff.length > 0 && (
                    <div className="flex flex-wrap gap-1.5">
                      {evalResult.word_diff.map((w, i) => (
                        <span
                          key={i}
                          className={`px-2.5 py-1 rounded-lg text-xs font-bold ${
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

                  <p className="text-xs leading-relaxed bg-card border border-border rounded-xl p-3">{evalResult.feedback_vi}</p>
                </div>
              )}

              <div className="rounded-2xl border border-border bg-secondary/30 p-4 space-y-2 text-xs">
                <div className="font-bold flex items-center gap-1.5 text-primary">
                  <CheckCircle2 className="h-4 w-4" /> Bài mẫu
                </div>
                <p className="leading-relaxed">{activePrompt.sample_answer}</p>
                {activePrompt.grammar_notes_vi && (
                  <p className="text-muted-foreground pt-1 border-t border-border">{activePrompt.grammar_notes_vi}</p>
                )}
              </div>
            </div>
          )}
        </div>
        </div>
      )}
    </div>
  );
}
