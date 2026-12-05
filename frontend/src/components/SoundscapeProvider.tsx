"use client";

import React, { createContext, useCallback, useContext, useEffect, useRef, useState } from "react";

export type BrainwavePreset = "alpha" | "beta" | "theta" | "gamma";

export interface PresetInfo {
  id: BrainwavePreset;
  name: string;
  hzLabel: string;
  beatHz: number;
  baseHz: number;
  purpose: string;
}

export const BRAINWAVE_PRESETS: Record<BrainwavePreset, PresetInfo> = {
  alpha: {
    id: "alpha",
    name: "Alpha · Học từ",
    hzLabel: "10 Hz",
    beatHz: 10,
    baseHz: 200,
    purpose: "Thư giãn sâu & nạp từ vựng",
  },
  beta: {
    id: "beta",
    name: "Beta · Giải đề",
    hzLabel: "16 Hz",
    beatHz: 16,
    baseHz: 220,
    purpose: "Tập trung cao độ & Ngữ pháp",
  },
  theta: {
    id: "theta",
    name: "Theta · Nhớ lâu",
    hzLabel: "6 Hz",
    beatHz: 6,
    baseHz: 174,
    purpose: "Củng cố trí nhớ dài hạn",
  },
  gamma: {
    id: "gamma",
    name: "Gamma · Siêu nhớ",
    hzLabel: "40 Hz",
    beatHz: 40,
    baseHz: 200,
    purpose: "Phản xạ & ghi nhớ tức thì",
  },
};

export type StudySfxKind = "flip" | "correct" | "wrong" | "milestone";

// Bus toàn cục để mọi thẻ <audio>, playAudioUrl và MediaRecorder tự động tạm ngưng sóng não khi nghe
const activeLocks = new Set<string>();
const lockListeners = new Set<(locked: boolean) => void>();
let resumeTimer: ReturnType<typeof setTimeout> | null = null;

function notifyLockChange() {
  const locked = activeLocks.size > 0;
  lockListeners.forEach((cb) => cb(locked));
}

export function acquireAudioLock(id: string) {
  if (resumeTimer) {
    clearTimeout(resumeTimer);
    resumeTimer = null;
  }
  activeLocks.add(id);
  notifyLockChange();
}

export function releaseAudioLock(id: string) {
  activeLocks.delete(id);
  if (activeLocks.size > 0) {
    notifyLockChange();
    return;
  }
  if (resumeTimer) clearTimeout(resumeTimer);
  resumeTimer = setTimeout(() => {
    resumeTimer = null;
    notifyLockChange();
  }, 350);
}

let sfxMutedGlobal = false;
let sfxCtx: AudioContext | null = null;

function getSharedAudioContext(): AudioContext | null {
  if (typeof window === "undefined") return null;
  const Ctor =
    window.AudioContext ||
    (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctor) return null;
  if (!sfxCtx) {
    sfxCtx = new Ctor();
  }
  if (sfxCtx.state === "suspended") {
    void sfxCtx.resume().catch(() => {});
  }
  return sfxCtx;
}

export function playStudySfx(kind: StudySfxKind) {
  if (sfxMutedGlobal) return;
  const ctx = getSharedAudioContext();
  if (!ctx) return;

  const now = ctx.currentTime;
  const playTone = (freq: number, start: number, dur: number, vol = 0.08, type: OscillatorType = "sine") => {
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, start);
    g.gain.setValueAtTime(0.0001, start);
    g.gain.linearRampToValueAtTime(vol, start + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, start + dur);
    osc.connect(g);
    g.connect(ctx.destination);
    osc.start(start);
    osc.stop(start + dur + 0.02);
  };

  if (kind === "flip") {
    playTone(440, now, 0.07, 0.035, "triangle");
    playTone(587.33, now + 0.03, 0.08, 0.03, "sine");
  } else if (kind === "correct") {
    playTone(523.25, now, 0.12, 0.07, "sine");
    playTone(659.25, now + 0.07, 0.18, 0.07, "sine");
  } else if (kind === "wrong") {
    playTone(240, now, 0.14, 0.05, "triangle");
    playTone(196, now + 0.08, 0.16, 0.045, "triangle");
  } else if (kind === "milestone") {
    playTone(523.25, now, 0.11, 0.07, "sine");
    playTone(659.25, now + 0.08, 0.11, 0.07, "sine");
    playTone(783.99, now + 0.16, 0.16, 0.08, "sine");
    playTone(1046.5, now + 0.24, 0.25, 0.08, "sine");
  }
}

interface SoundscapeContextValue {
  enabled: boolean;
  setEnabled: (val: boolean) => void;
  toggleEnabled: () => void;
  preset: BrainwavePreset;
  setPreset: (p: BrainwavePreset) => void;
  volume: number;
  setVolume: (v: number) => void;
  ambientRain: boolean;
  setAmbientRain: (v: boolean) => void;
  sfxEnabled: boolean;
  setSfxEnabled: (v: boolean) => void;
  pausedByListening: boolean;
  isActuallyPlaying: boolean;
}

const SoundscapeContext = createContext<SoundscapeContextValue | null>(null);

const STORAGE_KEY = "toeic_soundscape_v1";

export function SoundscapeProvider({ children }: { children: React.ReactNode }) {
  const [enabled, setEnabledState] = useState(false);
  const [preset, setPresetState] = useState<BrainwavePreset>("alpha");
  const [volume, setVolumeState] = useState(0.28);
  const [ambientRain, setAmbientRainState] = useState(true);
  const [sfxEnabled, setSfxEnabledState] = useState(true);
  const [pausedByListening, setPausedByListening] = useState(false);

  // Audio Graph Refs
  const engineRef = useRef<{
    ctx: AudioContext;
    masterGain: GainNode;
    leftOsc: OscillatorNode;
    rightOsc: OscillatorNode;
    padOsc: OscillatorNode;
    padGain: GainNode;
    noiseGain: GainNode;
    lfoOsc: OscillatorNode;
  } | null>(null);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw) as Partial<{
          enabled: boolean;
          preset: BrainwavePreset;
          volume: number;
          ambientRain: boolean;
          sfxEnabled: boolean;
        }>;
        if (parsed.preset && parsed.preset in BRAINWAVE_PRESETS) setPresetState(parsed.preset);
        if (typeof parsed.volume === "number") setVolumeState(Math.max(0.05, Math.min(1, parsed.volume)));
        if (typeof parsed.ambientRain === "boolean") setAmbientRainState(parsed.ambientRain);
        if (typeof parsed.sfxEnabled === "boolean") {
          setSfxEnabledState(parsed.sfxEnabled);
          sfxMutedGlobal = !parsed.sfxEnabled;
        }
        if (typeof parsed.enabled === "boolean") setEnabledState(parsed.enabled);
      }
    } catch {
      // ignore invalid storage
    }
  }, []);

  useEffect(() => {
    sfxMutedGlobal = !sfxEnabled;
    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({ enabled, preset, volume, ambientRain, sfxEnabled })
      );
    } catch {
      // ignore storage quota errors
    }
  }, [enabled, preset, volume, ambientRain, sfxEnabled]);

  useEffect(() => {
    const onLock = (locked: boolean) => setPausedByListening(locked);
    lockListeners.add(onLock);
    return () => {
      lockListeners.delete(onLock);
    };
  }, []);

  const ensureEngine = useCallback(() => {
    if (engineRef.current) return engineRef.current;
    const ctx = getSharedAudioContext();
    if (!ctx) return null;

    const masterGain = ctx.createGain();
    masterGain.gain.setValueAtTime(0.0001, ctx.currentTime);
    masterGain.connect(ctx.destination);

    // Kênh Trái & Phải chuẩn Binaural Stereo
    const leftOsc = ctx.createOscillator();
    const rightOsc = ctx.createOscillator();
    const leftGain = ctx.createGain();
    const rightGain = ctx.createGain();
    leftGain.gain.value = 0.28;
    rightGain.gain.value = 0.28;

    const leftPan = ctx.createStereoPanner();
    const rightPan = ctx.createStereoPanner();
    leftPan.pan.value = -0.95;
    rightPan.pan.value = 0.95;

    leftOsc.type = "sine";
    rightOsc.type = "sine";
    leftOsc.connect(leftGain).connect(leftPan).connect(masterGain);
    rightOsc.connect(rightGain).connect(rightPan).connect(masterGain);

    // Harmonic fifth drone siêu dịu
    const padOsc = ctx.createOscillator();
    padOsc.type = "triangle";
    const padFilter = ctx.createBiquadFilter();
    padFilter.type = "lowpass";
    padFilter.frequency.value = 340;
    const padGain = ctx.createGain();
    padGain.gain.value = 0.06;
    padOsc.connect(padFilter).connect(padGain).connect(masterGain);

    // Nhiễu hồng (Warm Rain) giúp dễ nghe ngay cả khi không đeo tai nghe
    const bufferSize = ctx.sampleRate * 3;
    const noiseBuffer = ctx.createBuffer(1, bufferSize, ctx.sampleRate);
    const out = noiseBuffer.getChannelData(0);
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    for (let i = 0; i < bufferSize; i++) {
      const white = Math.random() * 2 - 1;
      b0 = 0.99886 * b0 + white * 0.0555179;
      b1 = 0.99332 * b1 + white * 0.0750759;
      b2 = 0.96900 * b2 + white * 0.1538520;
      b3 = 0.86650 * b3 + white * 0.3104856;
      b4 = 0.55000 * b4 + white * 0.5329522;
      b5 = -0.7616 * b5 - white * 0.0168980;
      out[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.04;
      b6 = white * 0.115926;
    }
    const noiseSource = ctx.createBufferSource();
    noiseSource.buffer = noiseBuffer;
    noiseSource.loop = true;

    const noiseFilter = ctx.createBiquadFilter();
    noiseFilter.type = "lowpass";
    noiseFilter.frequency.value = 480;

    const noiseGain = ctx.createGain();
    noiseGain.gain.value = 0.42;

    // LFO nhịp sóng não nhẹ trên lớp nền
    const lfoOsc = ctx.createOscillator();
    const lfoGain = ctx.createGain();
    lfoGain.gain.value = 0.06;
    lfoOsc.connect(lfoGain).connect(noiseGain.gain);

    noiseSource.connect(noiseFilter).connect(noiseGain).connect(masterGain);

    leftOsc.start();
    rightOsc.start();
    padOsc.start();
    noiseSource.start();
    lfoOsc.start();

    engineRef.current = {
      ctx,
      masterGain,
      leftOsc,
      rightOsc,
      padOsc,
      padGain,
      noiseGain,
      lfoOsc,
    };
    return engineRef.current;
  }, []);

  const isActuallyPlaying = enabled && !pausedByListening;

  // Đồng bộ tần số + âm lượng + tự động ngưng khi nghe Audio học
  useEffect(() => {
    if (!enabled && !engineRef.current) return;
    const eng = ensureEngine();
    if (!eng) return;

    const now = eng.ctx.currentTime;
    const p = BRAINWAVE_PRESETS[preset];
    eng.leftOsc.frequency.setTargetAtTime(p.baseHz, now, 0.1);
    eng.rightOsc.frequency.setTargetAtTime(p.baseHz + p.beatHz, now, 0.1);
    eng.padOsc.frequency.setTargetAtTime(p.baseHz * 1.5, now, 0.1);
    eng.lfoOsc.frequency.setTargetAtTime(p.beatHz, now, 0.1);
    eng.noiseGain.gain.setTargetAtTime(ambientRain ? 0.42 : 0.001, now, 0.12);

    if (eng.ctx.state === "suspended" && isActuallyPlaying) {
      void eng.ctx.resume().catch(() => {});
    }

    const targetGain = isActuallyPlaying ? Math.max(0.02, volume * 0.45) : 0.0001;
    eng.masterGain.gain.cancelScheduledValues(now);
    eng.masterGain.gain.setTargetAtTime(targetGain, now, isActuallyPlaying ? 0.25 : 0.05);
  }, [enabled, preset, volume, ambientRain, isActuallyPlaying, ensureEngine]);

  // Nếu trình duyệt chặn autoplay khi mới load trang mà user đã bật sẵn trước đó, tự kích hoạt ở lần chạm đầu tiên
  useEffect(() => {
    if (!enabled) return;
    const unlock = () => {
      if (isActuallyPlaying) {
        const eng = ensureEngine();
        if (eng && eng.ctx.state === "suspended") {
          void eng.ctx.resume().catch(() => {});
        }
      }
    };
    window.addEventListener("pointerdown", unlock, { once: true });
    return () => window.removeEventListener("pointerdown", unlock);
  }, [enabled, isActuallyPlaying, ensureEngine]);

  const setEnabled = useCallback(
    (val: boolean) => {
      if (val) ensureEngine();
      setEnabledState(val);
    },
    [ensureEngine]
  );

  const toggleEnabled = useCallback(() => {
    setEnabledState((prev) => {
      const next = !prev;
      if (next) ensureEngine();
      return next;
    });
  }, [ensureEngine]);

  return (
    <SoundscapeContext.Provider
      value={{
        enabled,
        setEnabled,
        toggleEnabled,
        preset,
        setPreset: setPresetState,
        volume,
        setVolume: setVolumeState,
        ambientRain,
        setAmbientRain: setAmbientRainState,
        sfxEnabled,
        setSfxEnabled: setSfxEnabledState,
        pausedByListening,
        isActuallyPlaying,
      }}
    >
      {children}
    </SoundscapeContext.Provider>
  );
}

export function useSoundscape() {
  const ctx = useContext(SoundscapeContext);
  if (!ctx) {
    throw new Error("useSoundscape must be used within SoundscapeProvider");
  }
  return ctx;
}
