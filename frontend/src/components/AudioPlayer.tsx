"use client";

import { Pause, Play, RotateCcw, Volume2 } from "lucide-react";
import { useEffect, useId, useRef, useState } from "react";
import { acquireAudioLock, releaseAudioLock } from "@/components/SoundscapeProvider";

interface AudioPlayerProps {
  src: string;
  accentLabel?: string;
  compact?: boolean;
}

export function AudioPlayer({ src, accentLabel, compact = false }: AudioPlayerProps) {
  const lockId = useId();
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [playing, setPlaying] = useState(false);
  const [rate, setRate] = useState(1.0);
  const [current, setCurrent] = useState(0);
  const [duration, setDuration] = useState(0);

  useEffect(() => {
    setPlaying(false);
    setCurrent(0);
    setDuration(0);
    releaseAudioLock(`player_${lockId}`);
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.load();
    }
    return () => {
      releaseAudioLock(`player_${lockId}`);
    };
  }, [src, lockId]);

  useEffect(() => {
    if (audioRef.current) {
      audioRef.current.playbackRate = rate;
    }
  }, [rate]);

  const togglePlay = () => {
    const el = audioRef.current;
    if (!el) return;
    if (playing) el.pause();
    else {
      el.playbackRate = rate;
      void el.play();
    }
  };

  const restart = () => {
    const el = audioRef.current;
    if (!el) return;
    el.currentTime = 0;
    el.playbackRate = rate;
    void el.play();
  };

  const formatTime = (sec: number) => {
    if (!Number.isFinite(sec) || sec <= 0) return "0:00";
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${s < 10 ? "0" : ""}${s}`;
  };

  if (!src) return null;

  return (
    <div
      className={`rounded-2xl border border-border bg-secondary/50 ${
        compact ? "p-3" : "p-4"
      } flex flex-wrap items-center gap-3`}
    >
      <audio
        ref={audioRef}
        src={src}
        preload="metadata"
        onPlay={() => {
          setPlaying(true);
          acquireAudioLock(`player_${lockId}`);
        }}
        onPause={() => {
          setPlaying(false);
          releaseAudioLock(`player_${lockId}`);
        }}
        onEnded={() => {
          setPlaying(false);
          releaseAudioLock(`player_${lockId}`);
        }}
        onTimeUpdate={() => setCurrent(audioRef.current?.currentTime || 0)}
        onLoadedMetadata={() => setDuration(audioRef.current?.duration || 0)}
      />

      <button
        type="button"
        onClick={togglePlay}
        title={playing ? "Tạm dừng" : "Phát Audio"}
        className="h-11 w-11 rounded-xl bg-primary text-primary-foreground flex items-center justify-center hover:opacity-90 shadow-sm shrink-0"
      >
        {playing ? <Pause className="h-5 w-5" /> : <Play className="h-5 w-5 ml-0.5" />}
      </button>

      <button
        type="button"
        onClick={restart}
        title="Nghe lại từ đầu"
        className="h-11 w-11 rounded-xl border border-border bg-card flex items-center justify-center hover:bg-secondary shrink-0"
      >
        <RotateCcw className="h-5 w-5" />
      </button>

      <div className="flex-1 min-w-[150px] flex items-center gap-2.5">
        <Volume2 className="h-5 w-5 text-primary shrink-0" />
        <input
          type="range"
          min={0}
          max={duration || 1}
          step={0.1}
          value={current}
          onChange={(e) => {
            const v = Number(e.target.value);
            if (audioRef.current) audioRef.current.currentTime = v;
            setCurrent(v);
          }}
          className="w-full h-2 accent-blue-600 cursor-pointer"
        />
        <span className="text-xs font-mono font-bold text-muted-foreground shrink-0">
          {formatTime(current)}/{formatTime(duration)}
        </span>
      </div>

      <div className="flex items-center gap-1.5">
        {[0.85, 1.0, 1.15].map((r) => (
          <button
            key={r}
            type="button"
            onClick={() => setRate(r)}
            className={`h-9 px-2.5 rounded-xl text-xs font-bold border transition-colors ${
              rate === r
                ? "bg-primary text-primary-foreground border-primary"
                : "bg-card border-border text-muted-foreground hover:text-foreground"
            }`}
          >
            {r}x
          </button>
        ))}
        {accentLabel && (
          <span className="px-2.5 py-1.5 rounded-xl bg-blue-500/15 text-blue-700 dark:text-blue-300 text-xs font-bold">
            {accentLabel}
          </span>
        )}
      </div>
    </div>
  );
}
