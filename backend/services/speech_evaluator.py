from __future__ import annotations

import difflib
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import certifi
import numpy as np
import wave

_CA_PATH = certifi.where()
os.environ["SSL_CERT_FILE"] = _CA_PATH
os.environ["REQUESTS_CA_BUNDLE"] = _CA_PATH

_WHISPER_MODEL = None


def _get_whisper_model():
    global _WHISPER_MODEL
    if _WHISPER_MODEL is None:
        from faster_whisper import WhisperModel

        # Luôn chạy cpu int8 để khởi động nhanh (~1.6s) và tránh lỗi thiếu cuDNN DLL trên Windows
        model_size = os.environ.get("TOEIC_WHISPER_MODEL", "base.en")
        _WHISPER_MODEL = WhisperModel(model_size, device="cpu", compute_type="int8")
    return _WHISPER_MODEL


def _normalize_words(text: str) -> list[str]:
    clean = re.sub(r"[^a-zA-Z0-9'\s]", " ", text.lower())
    return [w.strip("'") for w in clean.split() if w.strip("'")]


def convert_to_wav_16k(input_path: Path, output_wav: Path) -> float:
    """Chuyển đổi file audio upload từ trình duyệt về 16kHz mono PCM và trả về thời lượng (giây)."""
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(input_path),
            "-ar",
            "16000",
            "-ac",
            "1",
            "-f",
            "wav",
            str(output_wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(output_wav),
        ],
        capture_output=True,
        text=True,
    )
    try:
        return max(0.5, float(probe.stdout.strip() or 1.0))
    except ValueError:
        return 1.0


def evaluate_speaking_audio(
    audio_bytes: bytes,
    source_ext: str,
    target_text: str,
    task_type: str = "read_aloud",
    key_phrases: list[str] | None = None,
) -> dict[str, Any]:
    """
    Phiên âm giọng nói người dùng bằng Faster-Whisper và đối chiếu từng từ.
    Trả về transcript_spoken, word_accuracy (0..100), wpm, estimated_ets_score, word_diff, feedback_vi.
    """
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        raw_file = tmp_dir / f"input.{source_ext.lstrip('.') or 'webm'}"
        wav_file = tmp_dir / "input_16k.wav"
        raw_file.write_bytes(audio_bytes)
        duration_sec = convert_to_wav_16k(raw_file, wav_file)

        model = _get_whisper_model()
        with wave.open(str(wav_file), "rb") as wf:
            pcm_bytes = wf.readframes(wf.getnframes())
        audio_np = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
        segments, _info = model.transcribe(
            audio_np,
            language="en",
            beam_size=3,
            vad_filter=True,
        )
        spoken_text = " ".join(seg.text.strip() for seg in segments if seg.text).strip()

    spoken_words = _normalize_words(spoken_text)
    target_words = _normalize_words(target_text)
    wpm = round((len(spoken_words) / duration_sec) * 60, 1) if duration_sec > 0 else 0.0

    word_diff: list[dict[str, str]] = []
    if task_type in ("read_aloud", "shadowing") and target_words:
        matcher = difflib.SequenceMatcher(None, target_words, spoken_words)
        matched = 0
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                for w in target_words[i1:i2]:
                    word_diff.append({"word": w, "status": "correct", "spoken": w})
                    matched += 1
            elif tag == "replace":
                ref_slice = target_words[i1:i2]
                hyp_slice = spoken_words[j1:j2]
                for idx, w in enumerate(ref_slice):
                    hyp_w = hyp_slice[idx] if idx < len(hyp_slice) else ""
                    word_diff.append({"word": w, "status": "mismatch", "spoken": hyp_w})
            elif tag == "delete":
                for w in target_words[i1:i2]:
                    word_diff.append({"word": w, "status": "missing", "spoken": ""})
            elif tag == "insert":
                for w in spoken_words[j1:j2]:
                    word_diff.append({"word": w, "status": "extra", "spoken": w})

        accuracy = round((matched / max(1, len(target_words))) * 100, 1)
    else:
        # Bài nói mở (Describe picture / Respond / Express opinion): đánh giá độ phủ từ khóa & độ dài
        phrases = [p.lower() for p in (key_phrases or []) if p]
        lower_spoken = spoken_text.lower()
        hits = [p for p in phrases if p in lower_spoken]
        for p in phrases:
            word_diff.append(
                {
                    "word": p,
                    "status": "correct" if p in lower_spoken else "missing",
                    "spoken": p if p in lower_spoken else "",
                }
            )
        phrase_ratio = (len(hits) / len(phrases)) if phrases else 0.75
        length_score = min(1.0, len(spoken_words) / (45 if task_type == "express_opinion" else 22))
        accuracy = round((phrase_ratio * 0.55 + length_score * 0.45) * 100, 1) if spoken_words else 0.0

    # Quy đổi thang ETS Speaking (0-5 cho Q11, 0-3 cho Q1-10)
    max_scale = 5 if task_type == "express_opinion" else 3
    if not spoken_words:
        ets_score = 0
    elif accuracy >= 85:
        ets_score = max_scale
    elif accuracy >= 65:
        ets_score = max(1, max_scale - 1)
    elif accuracy >= 40:
        ets_score = max(1, max_scale - 2)
    else:
        ets_score = 1

    # Phân tích nhận xét tiếng Việt cụ thể
    issues: list[str] = []
    missing_words = [item["word"] for item in word_diff if item["status"] == "missing"][:5]
    mismatch_words = [
        f"'{item['word']}' (nghe thành '{item['spoken']}')"
        for item in word_diff
        if item["status"] == "mismatch" and item["spoken"]
    ][:4]

    if not spoken_words:
        feedback = "Chưa ghi nhận được giọng nói tiếng Anh rõ ràng. Hãy kiểm tra micro và nói to, dứt khoát hơn."
    else:
        if task_type in ("read_aloud", "shadowing"):
            if accuracy >= 90:
                issues.append("Phát âm rất rõ ràng và chuẩn xác, giữ vững tốc độ tự nhiên!")
            elif accuracy >= 75:
                issues.append("Độ rõ tốt, chỉ cần chú ý thêm âm cuối (-s/-ed/-t/-d) ở một vài từ.")
            else:
                issues.append("Cần đọc chậm lại một chút để bật rõ từng âm tiết và tránh nuốt âm cuối.")
            if missing_words:
                issues.append(f"Từ bị lướt/bỏ sót: {', '.join(missing_words)}.")
            if mismatch_words:
                issues.append(f"Từ dễ nhầm phát âm: {', '.join(mismatch_words)}.")
        else:
            if len(spoken_words) < 15:
                issues.append("Câu trả lời hơi ngắn; hãy cố gắng triển khai đủ 2–3 ý rõ ràng để đạt band 650+.")
            if missing_words:
                issues.append(f"Gợi ý bổ sung từ khóa ghi điểm: {', '.join(missing_words)}.")
            if not issues:
                issues.append("Ý trả lời mạch lạc, bao phủ tốt từ khóa trọng tâm của đề bài!")

        if wpm > 0:
            if wpm < 95:
                issues.append(f"Tốc độ nói {wpm} từ/phút (hơi chậm, mục tiêu tự nhiên 115–145 từ/phút).")
            elif wpm > 165:
                issues.append(f"Tốc độ nói {wpm} từ/phút (hơi nhanh, nên ngắt nghỉ giữa các cụm từ).")
            else:
                issues.append(f"Tốc độ nói {wpm} từ/phút — rất cân bằng và tự nhiên.")
        feedback = " ".join(issues)

    return {
        "transcript_spoken": spoken_text,
        "word_accuracy": accuracy,
        "wpm": wpm,
        "duration_sec": round(duration_sec, 1),
        "estimated_ets_score": ets_score,
        "max_ets_score": max_scale,
        "word_diff": word_diff,
        "feedback_vi": feedback,
    }
