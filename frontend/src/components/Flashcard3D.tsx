"use client";

import { RotateCw, Sparkles, Volume2 } from "lucide-react";
import { playAudioUrl } from "@/lib/api";
import { playStudySfx } from "@/components/SoundscapeProvider";

interface Flashcard3DProps {
  word: string;
  ipa?: string;
  pos?: string;
  meaningVi: string;
  exampleEn?: string;
  exampleVi?: string;
  audioUsUrl?: string;
  audioUkUrl?: string;
  badgeText?: string;
  flipped: boolean;
  onToggleFlip: () => void;
  frontHint?: string;
}

export function Flashcard3D({
  word,
  ipa,
  pos,
  meaningVi,
  exampleEn,
  exampleVi,
  audioUsUrl,
  audioUkUrl,
  badgeText,
  flipped,
  onToggleFlip,
  frontHint = "Nhấn vào thẻ để lật",
}: Flashcard3DProps) {
  const handleFlip = () => {
    playStudySfx("flip");
    onToggleFlip();
  };

  return (
    <div
      role="button"
      tabIndex={0}
      onClick={handleFlip}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          handleFlip();
        }
      }}
      className="perspective-1200 w-full cursor-pointer select-none outline-none group"
    >
      <div
        className={`relative w-full min-h-[290px] sm:min-h-[320px] preserve-3d transition-transform duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] ${
          flipped ? "rotate-y-180" : ""
        }`}
      >
        {/* MẶT TRƯỚC: Từ vựng + IPA + Loa US/UK */}
        <div
          className={`absolute inset-0 backface-hidden rounded-3xl border-2 border-primary/25 bg-gradient-to-br from-card via-card to-blue-500/[0.06] p-6 sm:p-8 flex flex-col items-center justify-between text-center shadow-md group-hover:border-primary/50 group-hover:shadow-xl transition-shadow ${
            flipped ? "pointer-events-none" : ""
          }`}
        >
          <div className="w-full flex items-center justify-between gap-2">
            {badgeText ? (
              <span className="px-3 py-1 rounded-full bg-primary/10 text-primary text-xs font-extrabold">
                {badgeText}
              </span>
            ) : (
              <span />
            )}
            <div className="flex items-center gap-1.5">
              {pos && (
                <span className="px-2.5 py-1 rounded-full bg-secondary text-xs font-extrabold">
                  {pos}
                </span>
              )}
              <span className="h-8 w-8 rounded-full bg-secondary/70 flex items-center justify-center text-muted-foreground group-hover:text-primary transition-colors">
                <RotateCw className="h-4 w-4" />
              </span>
            </div>
          </div>

          <div className="space-y-3 my-auto py-3">
            <h2 className="text-4xl sm:text-5xl font-black tracking-tight text-foreground">
              {word}
            </h2>
            {ipa && <div className="text-base font-mono text-muted-foreground">{ipa}</div>}

            <div className="flex flex-wrap justify-center gap-2.5 pt-2">
              {audioUsUrl && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    playAudioUrl(audioUsUrl);
                  }}
                  className="h-11 px-4 rounded-2xl bg-blue-600 text-white text-xs sm:text-sm font-extrabold flex items-center gap-1.5 shadow-sm hover:scale-[1.03] active:scale-95 transition-transform"
                >
                  <Volume2 className="h-4 w-4" /> Nghe US
                </button>
              )}
              {audioUkUrl && (
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    playAudioUrl(audioUkUrl);
                  }}
                  className="h-11 px-4 rounded-2xl border border-border bg-card text-xs sm:text-sm font-extrabold flex items-center gap-1.5 hover:bg-secondary hover:scale-[1.03] active:scale-95 transition-transform"
                >
                  <Volume2 className="h-4 w-4 text-emerald-600" /> Nghe UK
                </button>
              )}
            </div>
          </div>

          <div className="text-xs font-semibold text-muted-foreground flex items-center gap-1.5">
            <RotateCw className="h-3.5 w-3.5" /> {frontHint}
          </div>
        </div>

        {/* MẶT SAU: Nghĩa tiếng Việt + Ví dụ song ngữ + Nghe câu */}
        <div
          className={`absolute inset-0 backface-hidden rotate-y-180 rounded-3xl border-2 border-emerald-500/40 bg-gradient-to-br from-emerald-500/[0.08] via-card to-blue-600/[0.08] p-6 sm:p-8 flex flex-col items-center justify-between text-center shadow-lg ${
            !flipped ? "pointer-events-none" : ""
          }`}
        >
          <div className="w-full flex items-center justify-between gap-2">
            <span className="px-3 py-1 rounded-full bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 text-xs font-extrabold flex items-center gap-1">
              <Sparkles className="h-3.5 w-3.5" /> {word}
            </span>
            <span className="h-8 w-8 rounded-full bg-secondary/70 flex items-center justify-center text-muted-foreground">
              <RotateCw className="h-4 w-4" />
            </span>
          </div>

          <div className="space-y-3 my-auto w-full max-w-lg">
            <div className="text-2xl sm:text-3xl font-black text-emerald-600 dark:text-emerald-400">
              {meaningVi}
            </div>

            {exampleEn && (
              <div className="rounded-2xl border border-border bg-card/90 p-4 space-y-1.5 text-sm shadow-xs">
                <p className="font-semibold leading-relaxed">“{exampleEn}”</p>
                {exampleVi && <p className="text-xs text-muted-foreground">{exampleVi}</p>}
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation();
                    playAudioUrl(
                      `/api/audio/tts?text=${encodeURIComponent(exampleEn)}&voice=US_M`
                    );
                  }}
                  className="mt-1 inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-primary/10 text-primary text-xs font-extrabold hover:bg-primary/20 transition-colors"
                >
                  <Volume2 className="h-3.5 w-3.5" /> Nghe câu ví dụ
                </button>
              </div>
            )}
          </div>

          <div className="text-xs font-semibold text-muted-foreground">Chạm lại để xem mặt trước</div>
        </div>
      </div>
    </div>
  );
}
