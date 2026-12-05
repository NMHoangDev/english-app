"use client";

import { useState } from "react";
import {
  Brain,
  CloudRain,
  Headphones,
  Pause,
  Play,
  SlidersHorizontal,
  Sparkles,
  Volume2,
  VolumeX,
} from "lucide-react";
import {
  BRAINWAVE_PRESETS,
  BrainwavePreset,
  useSoundscape,
} from "@/components/SoundscapeProvider";

export function BrainwaveWidget({
  collapsed = false,
  compactMobile = false,
}: {
  collapsed?: boolean;
  compactMobile?: boolean;
}) {
  const {
    enabled,
    toggleEnabled,
    preset,
    setPreset,
    volume,
    setVolume,
    ambientRain,
    setAmbientRain,
    sfxEnabled,
    setSfxEnabled,
    pausedByListening,
    isActuallyPlaying,
  } = useSoundscape();

  const [openDrawer, setOpenDrawer] = useState(false);
  const currentPreset = BRAINWAVE_PRESETS[preset];

  if (compactMobile) {
    return (
      <div className="relative">
        <button
          type="button"
          onClick={() => setOpenDrawer((o) => !o)}
          aria-label="Âm thanh sóng não"
          className={`h-10 px-2.5 rounded-xl border flex items-center gap-1.5 text-xs font-extrabold transition-colors ${
            isActuallyPlaying
              ? "border-indigo-500/40 bg-indigo-500/15 text-indigo-600 dark:text-indigo-300"
              : pausedByListening && enabled
              ? "border-amber-500/40 bg-amber-500/15 text-amber-600"
              : "border-border text-muted-foreground"
          }`}
        >
          <Brain className="h-4 w-4" />
          <span>{pausedByListening && enabled ? "Tạm ngưng" : currentPreset.hzLabel}</span>
        </button>

        {openDrawer && (
          <div className="fixed inset-x-4 top-16 z-50 rounded-3xl border border-border bg-card p-4 shadow-2xl space-y-3 animate-fade-up">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 font-black text-sm">
                <Brain className="h-5 w-5 text-indigo-600" />
                Sóng Não Ghi Nhớ
              </div>
              <button
                type="button"
                onClick={toggleEnabled}
                className={`h-9 px-3.5 rounded-xl text-xs font-extrabold flex items-center gap-1.5 ${
                  enabled ? "bg-indigo-600 text-white" : "bg-secondary text-foreground"
                }`}
              >
                {enabled ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
                {enabled ? "Đang bật" : "Bật ngay"}
              </button>
            </div>

            {pausedByListening && enabled && (
              <div className="rounded-xl bg-amber-500/15 px-3 py-1.5 text-[11px] font-bold text-amber-700 dark:text-amber-300 flex items-center gap-1.5">
                <Headphones className="h-3.5 w-3.5" /> Đã tự ngưng để nhường Audio luyện nghe
              </div>
            )}

            <div className="grid grid-cols-2 gap-1.5">
              {(Object.keys(BRAINWAVE_PRESETS) as BrainwavePreset[]).map((k) => {
                const p = BRAINWAVE_PRESETS[k];
                return (
                  <button
                    key={k}
                    type="button"
                    onClick={() => setPreset(k)}
                    className={`p-2 rounded-xl border text-left transition-all ${
                      preset === k
                        ? "border-indigo-500 bg-indigo-500/10 text-indigo-700 dark:text-indigo-300"
                        : "border-border bg-background"
                    }`}
                  >
                    <div className="text-xs font-extrabold">{p.name}</div>
                    <div className="text-[10px] text-muted-foreground">{p.purpose}</div>
                  </button>
                );
              })}
            </div>

            <div className="flex items-center gap-3">
              <Volume2 className="h-4 w-4 text-muted-foreground shrink-0" />
              <input
                type="range"
                min={0.05}
                max={0.9}
                step={0.05}
                value={volume}
                onChange={(e) => setVolume(Number(e.target.value))}
                className="flex-1 accent-indigo-600"
              />
              <button
                type="button"
                onClick={() => setAmbientRain(!ambientRain)}
                className={`h-8 px-2.5 rounded-lg border text-[11px] font-bold flex items-center gap-1 ${
                  ambientRain ? "bg-blue-500/15 border-blue-500/30 text-blue-600" : "border-border"
                }`}
              >
                <CloudRain className="h-3.5 w-3.5" /> Mưa
              </button>
            </div>
          </div>
        )}
      </div>
    );
  }

  if (collapsed) {
    return (
      <button
        type="button"
        onClick={toggleEnabled}
        title={
          pausedByListening && enabled
            ? "Tạm ngưng sóng não để nghe Audio"
            : `Sóng não ${currentPreset.name} (${enabled ? "Bật" : "Tắt"})`
        }
        className={`h-11 w-11 rounded-xl border flex items-center justify-center transition-all ${
          isActuallyPlaying
            ? "border-indigo-500/50 bg-indigo-500/15 text-indigo-600 dark:text-indigo-300"
            : pausedByListening && enabled
            ? "border-amber-500/50 bg-amber-500/15 text-amber-600"
            : "border-border bg-secondary/50 text-muted-foreground hover:bg-secondary"
        }`}
      >
        <Brain className="h-5 w-5" />
      </button>
    );
  }

  return (
    <div className="rounded-2xl border border-border bg-gradient-to-br from-indigo-500/[0.08] via-card to-blue-500/[0.05] p-3 space-y-2.5">
      <div className="flex items-center justify-between gap-2">
        <button
          type="button"
          onClick={toggleEnabled}
          className="flex items-center gap-2 text-left min-w-0 flex-1"
        >
          <span
            className={`h-9 w-9 rounded-xl flex items-center justify-center shrink-0 transition-colors ${
              isActuallyPlaying
                ? "bg-indigo-600 text-white shadow-sm"
                : pausedByListening && enabled
                ? "bg-amber-500 text-white"
                : "bg-secondary text-muted-foreground"
            }`}
          >
            {isActuallyPlaying ? (
              <div className="flex items-end gap-0.5 h-4">
                <span className="w-1 h-4 bg-white rounded-full eq-bar" />
                <span className="w-1 h-3 bg-white rounded-full eq-bar eq-bar-2" />
                <span className="w-1 h-4 bg-white rounded-full eq-bar eq-bar-3" />
              </div>
            ) : (
              <Brain className="h-4 w-4" />
            )}
          </span>
          <div className="min-w-0">
            <div className="text-xs font-black truncate">{currentPreset.name}</div>
            <div className="text-[10px] font-bold truncate text-muted-foreground">
              {!enabled
                ? "Nhấn để bật sóng não"
                : pausedByListening
                ? "Tạm ngưng (đang nghe Audio)"
                : `Đang phát · ${currentPreset.hzLabel}`}
            </div>
          </div>
        </button>

        <button
          type="button"
          onClick={() => setOpenDrawer((o) => !o)}
          title="Tùy chỉnh tần số sóng não"
          className="h-8 w-8 rounded-lg hover:bg-secondary flex items-center justify-center text-muted-foreground shrink-0"
        >
          <SlidersHorizontal className="h-4 w-4" />
        </button>
      </div>

      {openDrawer && (
        <div className="pt-2 border-t border-border space-y-2.5 animate-fade-up">
          <div className="grid grid-cols-2 gap-1.5">
            {(Object.keys(BRAINWAVE_PRESETS) as BrainwavePreset[]).map((k) => {
              const p = BRAINWAVE_PRESETS[k];
              return (
                <button
                  key={k}
                  type="button"
                  onClick={() => setPreset(k)}
                  className={`px-2 py-1.5 rounded-lg border text-[11px] font-bold text-left transition-all ${
                    preset === k
                      ? "border-indigo-500 bg-indigo-500/15 text-indigo-700 dark:text-indigo-300"
                      : "border-border bg-background hover:bg-secondary"
                  }`}
                >
                  <div>{p.hzLabel}</div>
                  <div className="text-[9px] opacity-80 truncate">{p.name.split(" · ")[0]}</div>
                </button>
              );
            })}
          </div>

          <div className="flex items-center gap-2">
            <Volume2 className="h-3.5 w-3.5 text-muted-foreground shrink-0" />
            <input
              type="range"
              min={0.05}
              max={0.9}
              step={0.05}
              value={volume}
              onChange={(e) => setVolume(Number(e.target.value))}
              className="flex-1 h-1.5 accent-indigo-600"
            />
          </div>

          <div className="flex gap-1.5">
            <button
              type="button"
              onClick={() => setAmbientRain(!ambientRain)}
              className={`flex-1 h-7 rounded-lg border text-[10px] font-bold flex items-center justify-center gap-1 ${
                ambientRain
                  ? "border-blue-500/40 bg-blue-500/15 text-blue-600"
                  : "border-border text-muted-foreground"
              }`}
            >
              <CloudRain className="h-3 w-3" /> Mưa nền
            </button>
            <button
              type="button"
              onClick={() => setSfxEnabled(!sfxEnabled)}
              className={`flex-1 h-7 rounded-lg border text-[10px] font-bold flex items-center justify-center gap-1 ${
                sfxEnabled
                  ? "border-emerald-500/40 bg-emerald-500/15 text-emerald-600"
                  : "border-border text-muted-foreground"
              }`}
            >
              {sfxEnabled ? <Sparkles className="h-3 w-3" /> : <VolumeX className="h-3 w-3" />}
              SFX
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
