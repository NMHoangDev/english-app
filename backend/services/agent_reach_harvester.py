from __future__ import annotations

import json
import os
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

import certifi

def _resolve_agent_reach_tool() -> Path | None:
    env_path = os.getenv("AGENT_REACH_TOOL_PATH", "").strip()
    candidates = [
        Path(env_path) if env_path else None,
        Path(__file__).resolve().parents[3] / "tools" / "agent_reach_tool.py",
        Path(__file__).resolve().parents[1] / "tools" / "agent_reach_tool.py",
    ]
    for candidate in candidates:
        if candidate and candidate.exists():
            return candidate
    return None


def _clean_env() -> dict[str, str]:
    env = os.environ.copy()
    ca = certifi.where()
    env["SSL_CERT_FILE"] = ca
    env["REQUESTS_CA_BUNDLE"] = ca
    env["PYTHONUTF8"] = "1"
    return env


def run_agent_reach(args: list[str], timeout: int = 45) -> dict[str, Any]:
    """Gọi tool Agent-Reach (nếu được cấu hình) và parse JSON Envelope."""
    tool_path = _resolve_agent_reach_tool()
    if tool_path is None:
        return {"ok": False, "error": {"message": "Chưa cấu hình AGENT_REACH_TOOL_PATH trên máy chủ này"}}

    cmd = [sys.executable, str(tool_path), *args]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=_clean_env(),
    )
    raw_out = (proc.stdout or "").strip()
    if not raw_out:
        return {
            "ok": False,
            "error": {"message": (proc.stderr or "Agent-Reach không trả về dữ liệu").strip()},
        }
    # Tìm dòng JSON cuối cùng phòng trường hợp có log text đi kèm
    for line in reversed(raw_out.splitlines()):
        line_s = line.strip()
        if line_s.startswith("{") and line_s.endswith("}"):
            try:
                return json.loads(line_s)
            except json.JSONDecodeError:
                continue
    return {"ok": proc.returncode == 0, "raw": raw_out}


def get_channels_health() -> dict[str, Any]:
    res = run_agent_reach(["doctor"], timeout=25)
    return res


def harvest_study_resources(query: str, channel: str = "web", limit: int = 5) -> list[dict[str, Any]]:
    """Thu thập học liệu TOEIC 650+ / Ngữ pháp / Listening từ Agent-Reach (web hoặc youtube)."""
    if channel == "youtube":
        res = run_agent_reach(["channel", "youtube", "search", query, "--limit", str(limit)], timeout=45)
    else:
        res = run_agent_reach(["channel", "web", "search", query], timeout=45)

    items = res.get("items") or []
    normalized: list[dict[str, Any]] = []
    for item in items[:limit]:
        url = (item.get("url") or "").strip()
        title = (item.get("title") or "Học liệu TOEIC").strip()
        text = (item.get("text") or item.get("description") or "").strip()
        if not url:
            continue
        notes = [line.strip(" -•#") for line in text.splitlines() if len(line.strip()) > 24][:6]
        normalized.append(
            {
                "id": f"ar_{uuid.uuid4().hex[:10]}",
                "channel": channel,
                "title": title[:160],
                "url": url,
                "topic": query[:80],
                "summary_vi": f"Nguồn tham khảo chuẩn từ {channel.upper()} phục vụ luyện thi TOEIC 650+.",
                "extracted_notes": notes,
            }
        )
    return normalized


def read_url_content(url: str) -> dict[str, Any]:
    return run_agent_reach(["read", url], timeout=45)
