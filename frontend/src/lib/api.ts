import { acquireAudioLock, releaseAudioLock } from "@/components/SoundscapeProvider";

export const API_BASE = "";

export interface VocabItem {
  id: string;
  word: string;
  ipa: string;
  pos: string;
  meaning_vi: string;
  example_en: string;
  example_vi: string;
  topic: string;
  day_number: number;
  toeic_part: number;
  audio_us_url: string;
  audio_uk_url: string;
  is_saved: number;
  ease_factor: number;
  interval_days: number;
  repetitions: number;
  lapses: number;
  next_review_at: string;
}

export interface QuestionItem {
  id: string;
  exam_id: string;
  question_number: number;
  part: number;
  group_id: string;
  group_title: string;
  group_passage: string;
  group_passage_vi: string;
  prompt: string;
  options: Record<string, string>;
  correct_option: string;
  audio_url: string;
  image_url: string;
  transcript: string;
  transcript_vi: string;
  speaker_accents: string;
  grammar_topic: string;
  grammar_formula: string;
  explanation_vi: string;
  distractor_analysis: Record<string, string>;
  key_vocab: Array<{ word: string; ipa?: string; pos?: string; meaning_vi: string; example?: string }>;
  selected_option?: string;
  is_correct?: boolean;
  flagged?: boolean;
}

export interface ExamSummary {
  id: string;
  title: string;
  subtitle: string;
  exam_type: string;
  target_score: number;
  duration_minutes: number;
  total_questions: number;
  source_tag: string;
  attempt_count: number;
  best_score: number | null;
}

export interface RoadmapItem {
  id: string;
  week_number: number;
  day_number: number;
  phase_name: string;
  title: string;
  focus_skill: string;
  description_vi: string;
  target_link: string;
  est_minutes: number;
  is_completed: number;
}

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    cache: "no-store",
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

let currentInlineAudio: HTMLAudioElement | null = null;
let currentInlineLockId = "";

export function playAudioUrl(url: string): HTMLAudioElement | null {
  if (!url) return null;
  if (currentInlineAudio) {
    currentInlineAudio.pause();
    if (currentInlineLockId) releaseAudioLock(currentInlineLockId);
  }
  const lockId = `inline_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
  const audio = new Audio(url);
  currentInlineAudio = audio;
  currentInlineLockId = lockId;

  const cleanup = () => {
    releaseAudioLock(lockId);
    if (currentInlineAudio === audio) {
      currentInlineAudio = null;
      currentInlineLockId = "";
    }
  };

  acquireAudioLock(lockId);
  audio.addEventListener("ended", cleanup, { once: true });
  audio.addEventListener("error", cleanup, { once: true });
  void audio.play().catch(() => cleanup());
  return audio;
}
