from __future__ import annotations

import asyncio
import hashlib
import os
import subprocess
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Iterable

import certifi

# Khắc phục SSL_CERT_FILE hỏng trên Windows trước khi gọi edge-tts / HTTPS
_CA_PATH = certifi.where()
os.environ["SSL_CERT_FILE"] = _CA_PATH
os.environ["REQUESTS_CA_BUNDLE"] = _CA_PATH

VOICE_POOL = {
    "US_M": "en-US-AndrewNeural",
    "US_F": "en-US-AvaNeural",
    "UK_M": "en-GB-RyanNeural",
    "UK_F": "en-GB-SoniaNeural",
    "AU_M": "en-AU-WilliamNeural",
    "AU_F": "en-AU-NatashaNeural",
    "CA_M": "en-CA-LiamNeural",
    "CA_F": "en-CA-ClaraNeural",
}

FALLBACK_VOICES = [
    "en-US-AndrewNeural",
    "en-US-AvaNeural",
    "en-GB-RyanNeural",
    "en-GB-SoniaNeural",
]


def _google_tts_fallback(text: str, out_mp3: Path, lang: str = "en") -> bool:
    """Dự phòng Google Translate TTS khi Microsoft Edge-TTS từ chối gói audio."""
    try:
        chunks: list[str] = []
        words = text.strip().split()
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 <= 170:
                cur = f"{cur} {w}".strip()
            else:
                if cur:
                    chunks.append(cur)
                cur = w
        if cur:
            chunks.append(cur)

        if not chunks:
            return False

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            part_files: list[Path] = []
            for idx, chunk in enumerate(chunks):
                q = urllib.parse.quote(chunk)
                url = (
                    f"https://translate.google.com/translate_tts?"
                    f"ie=UTF-8&client=tw-ob&tl={lang}&q={q}"
                )
                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": "Mozilla/5.0"},
                )
                part_path = tmp_dir / f"p_{idx}.mp3"
                with urllib.request.urlopen(req, timeout=15) as resp:
                    part_path.write_bytes(resp.read())
                part_files.append(part_path)

            if len(part_files) == 1:
                out_mp3.write_bytes(part_files[0].read_bytes())
                return True

            concat_txt = tmp_dir / "list.txt"
            concat_txt.write_text(
                "\n".join(f"file '{p.as_posix()}'" for p in part_files),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(concat_txt),
                    "-c:a",
                    "libmp3lame",
                    "-b:a",
                    "128k",
                    str(out_mp3),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return out_mp3.exists() and out_mp3.stat().st_size > 0
    except Exception:
        return False


async def _edge_tts_once(text: str, voice: str, out_mp3: Path, rate: str = "+0%") -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(out_mp3))


async def synthesize_line_async(
    text: str,
    out_mp3: Path,
    voice_key: str = "US_M",
    rate: str = "+0%",
) -> Path:
    """Sinh 1 file MP3 giọng bản xứ có retry xoay vòng giọng và fallback Google TTS."""
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    if out_mp3.exists() and out_mp3.stat().st_size > 512:
        return out_mp3

    primary_voice = VOICE_POOL.get(voice_key, voice_key if "-" in voice_key else "en-US-AndrewNeural")
    candidates = [primary_voice] + [v for v in FALLBACK_VOICES if v != primary_voice]

    for voice in candidates:
        try:
            await _edge_tts_once(text, voice, out_mp3, rate=rate)
            if out_mp3.exists() and out_mp3.stat().st_size > 512:
                return out_mp3
        except Exception:
            if out_mp3.exists():
                out_mp3.unlink(missing_ok=True)
            await asyncio.sleep(0.25)

    lang = "en-gb" if "GB" in voice_key else "en"
    if _google_tts_fallback(text, out_mp3, lang=lang):
        return out_mp3
    raise RuntimeError(f"Không thể sinh audio cho đoạn văn bản: {text[:60]}")


def _make_silence_mp3(duration_sec: float, out_mp3: Path) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=24000:cl=mono",
            "-t",
            f"{duration_sec:.2f}",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "128k",
            str(out_mp3),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


async def synthesize_dialogue_async(
    turns: Iterable[tuple[str, str]],
    out_mp3: Path,
    pause_seconds: float = 0.55,
    rate: str = "+0%",
) -> Path:
    """
    Ghép hội thoại nhiều người nói (Part 3 / Part 2 / Part 1 A-B-C-D) thành 1 file MP3 đồng nhất.
    turns: danh sách (voice_key, text)
    """
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    if out_mp3.exists() and out_mp3.stat().st_size > 1024:
        return out_mp3

    turn_list = [(vk, txt.strip()) for vk, txt in turns if txt and txt.strip()]
    if not turn_list:
        raise ValueError("Danh sách lượt thoại rỗng")

    if len(turn_list) == 1:
        vk, txt = turn_list[0]
        return await synthesize_line_async(txt, out_mp3, voice_key=vk, rate=rate)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        silence_file = tmp_dir / "silence.mp3"
        _make_silence_mp3(pause_seconds, silence_file)

        concat_items: list[Path] = []
        for idx, (vk, txt) in enumerate(turn_list):
            part_mp3 = tmp_dir / f"turn_{idx:02d}.mp3"
            await synthesize_line_async(txt, part_mp3, voice_key=vk, rate=rate)
            # Chuẩn hóa tần số 24kHz mono trước khi concat để không bị méo tiếng
            norm_mp3 = tmp_dir / f"norm_{idx:02d}.mp3"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(part_mp3),
                    "-ar",
                    "24000",
                    "-ac",
                    "1",
                    "-c:a",
                    "libmp3lame",
                    "-b:a",
                    "128k",
                    str(norm_mp3),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            concat_items.append(norm_mp3)
            if idx < len(turn_list) - 1:
                concat_items.append(silence_file)

        list_txt = tmp_dir / "concat.txt"
        list_txt.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in concat_items),
            encoding="utf-8",
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_txt),
                "-c:a",
                "libmp3lame",
                "-b:a",
                "128k",
                str(out_mp3),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return out_mp3


def stable_audio_filename(prefix: str, text: str) -> str:
    digest = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
    return f"{prefix}_{digest}.mp3"
