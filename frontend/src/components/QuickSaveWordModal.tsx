"use client";

import { BookmarkPlus, Check, Volume2, X } from "lucide-react";
import { useState } from "react";
import { apiFetch, playAudioUrl } from "@/lib/api";

interface QuickSaveWordModalProps {
  initialWord?: string;
  initialIpa?: string;
  initialPos?: string;
  initialMeaning?: string;
  initialExample?: string;
  sourceQuestionId?: string;
  onClose: () => void;
  onSaved?: (word: string) => void;
}

export function QuickSaveWordModal({
  initialWord = "",
  initialIpa = "",
  initialPos = "n",
  initialMeaning = "",
  initialExample = "",
  sourceQuestionId = "",
  onClose,
  onSaved,
}: QuickSaveWordModalProps) {
  const [word, setWord] = useState(initialWord);
  const [ipa, setIpa] = useState(initialIpa);
  const [pos, setPos] = useState(initialPos);
  const [meaning, setMeaning] = useState(initialMeaning);
  const [example, setExample] = useState(initialExample);
  const [saving, setSaving] = useState(false);
  const [done, setDone] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!word.trim() || !meaning.trim()) return;
    setSaving(true);
    try {
      await apiFetch("/api/vocab", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          word: word.trim(),
          ipa: ipa.trim(),
          pos,
          meaning_vi: meaning.trim(),
          example_en: example.trim(),
          topic: "Saved from Exam",
          source_question_id: sourceQuestionId,
          is_saved: 1,
        }),
      });
      setDone(true);
      onSaved?.(word.trim());
      setTimeout(onClose, 700);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="w-full max-w-md rounded-2xl border border-border bg-card p-5 shadow-xl">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-bold text-lg flex items-center gap-2">
            <BookmarkPlus className="h-5 w-5 text-primary" />
            Lưu từ mới vào Kho Ôn SRS
          </h3>
          <button type="button" onClick={onClose} className="p-1 rounded-lg hover:bg-secondary">
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSave} className="space-y-3">
          <div>
            <label className="block text-xs font-semibold text-muted-foreground mb-1">Từ vựng / Cụm từ</label>
            <div className="flex gap-2">
              <input
                value={word}
                onChange={(e) => setWord(e.target.value)}
                required
                className="flex-1 rounded-lg border border-border bg-background px-3 py-2 text-sm"
                placeholder="vd: reimburse"
              />
              {word.trim() && (
                <button
                  type="button"
                  onClick={() => playAudioUrl(`/api/audio/tts?text=${encodeURIComponent(word.trim())}&voice=US_F`)}
                  className="px-3 rounded-lg border border-border bg-secondary hover:bg-secondary/80 text-xs font-medium flex items-center gap-1"
                >
                  <Volume2 className="h-3.5 w-3.5" /> US
                </button>
              )}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block text-xs font-semibold text-muted-foreground mb-1">Phiên âm IPA</label>
              <input
                value={ipa}
                onChange={(e) => setIpa(e.target.value)}
                className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm"
                placeholder="/ˌriːɪmˈbɜːrs/"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-muted-foreground mb-1">Từ loại</label>
              <select
                value={pos}
                onChange={(e) => setPos(e.target.value)}
                className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm"
              >
                <option value="n">Danh từ (n)</option>
                <option value="v">Động từ (v)</option>
                <option value="adj">Tính từ (adj)</option>
                <option value="adv">Trạng từ (adv)</option>
                <option value="prep">Giới từ (prep)</option>
                <option value="phrase">Cụm từ (phrase)</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-muted-foreground mb-1">Nghĩa tiếng Việt</label>
            <input
              value={meaning}
              onChange={(e) => setMeaning(e.target.value)}
              required
              className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm"
              placeholder="hoàn trả chi phí"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-muted-foreground mb-1">Câu ví dụ TOEIC</label>
            <textarea
              value={example}
              onChange={(e) => setExample(e.target.value)}
              rows={2}
              className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm"
              placeholder="The company reimburses approved travel expenses."
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-secondary"
            >
              Đóng
            </button>
            <button
              type="submit"
              disabled={saving || done}
              className="px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-semibold flex items-center gap-1.5 hover:opacity-90 disabled:opacity-60"
            >
              {done ? <Check className="h-4 w-4" /> : <BookmarkPlus className="h-4 w-4" />}
              {done ? "Đã lưu vào Kho!" : saving ? "Đang lưu..." : "Lưu từ mới"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
