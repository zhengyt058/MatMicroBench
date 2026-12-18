"""Load agent transcripts and normalize Harbor ATIF traces for the graders."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


OPENCLAW_COMPAT_PATH = Path("/root/.openclaw/agents/main/sessions/chat.jsonl")
TRANSCRIPT_CANDIDATES = (
    Path("/logs/agent/trajectory.json"),
    OPENCLAW_COMPAT_PATH,
    Path("/claude_code/log/chat.json"),
)


def _safe_json_loads(text: str) -> Any | None:
    try:
        return json.loads(text)
    except Exception:
        return None


def _parse_json_lines(raw: str) -> list[Any]:
    rows: list[Any] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        parsed = _safe_json_loads(line)
        if parsed is not None:
            rows.append(parsed)
    return rows


def _text_content(value: Any) -> str:
    if isinstance(value, str):
        return value
    if not isinstance(value, list):
        return ""

    texts: list[str] = []
    for part in value:
        if not isinstance(part, dict):
            continue
        if part.get("type") == "text" and isinstance(part.get("text"), str):
            texts.append(part["text"])
    return "\n".join(texts)


def _atif_to_openclaw(trajectory: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert the ATIF fields used by Harbor agents to the OpenClaw-style message shape."""
    rows: list[dict[str, Any]] = []
    steps = trajectory.get("steps")
    if not isinstance(steps, list):
        return rows

    for step in steps:
        if not isinstance(step, dict):
            continue
        source = step.get("source")
        if source not in ("system", "user", "agent"):
            continue

        if source == "agent":
            content: list[dict[str, Any]] = []
            message = _text_content(step.get("message"))
            if message:
                content.append({"type": "text", "text": message})

            tool_calls = step.get("tool_calls")
            if isinstance(tool_calls, list):
                for tool_call in tool_calls:
                    if not isinstance(tool_call, dict):
                        continue
                    content.append(
                        {
                            "type": "toolCall",
                            "id": str(tool_call.get("tool_call_id", "")),
                            "name": str(tool_call.get("function_name", "")),
                            "arguments": tool_call.get("arguments", {}),
                        }
                    )

            rows.append(
                {
                    "type": "message",
                    "message": {
                        "role": "assistant",
                        "content": content or message,
                    },
                }
            )

            observation = step.get("observation")
            results = (
                observation.get("results") if isinstance(observation, dict) else None
            )
            if isinstance(results, list):
                for result in results:
                    if not isinstance(result, dict):
                        continue
                    rows.append(
                        {
                            "type": "message",
                            "message": {
                                "role": "toolResult",
                                "toolCallId": result.get("source_call_id"),
                                "content": result.get("content", ""),
                            },
                        }
                    )
            continue

        rows.append(
            {
                "type": "message",
                "message": {
                    "role": source,
                    "content": _text_content(step.get("message")),
                },
            }
        )
    return rows


def _normalize(parsed: Any) -> list[Any]:
    if isinstance(parsed, list):
        return parsed
    if not isinstance(parsed, dict):
        return []

    schema_version = parsed.get("schema_version")
    if isinstance(schema_version, str) and schema_version.startswith("ATIF-"):
        return _atif_to_openclaw(parsed)

    for key in ("transcript", "messages", "chat"):
        value = parsed.get(key)
        if isinstance(value, list):
            return value
    return [parsed]


def _read_transcript_file(path: Path) -> list[Any]:
    if not path.exists():
        return []
    try:
        raw = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []

    parsed = _safe_json_loads(raw)
    if parsed is not None:
        return _normalize(parsed)
    return _parse_json_lines(raw)


def load_transcript(path_str: str = "") -> list[Any]:
    candidates = ([Path(path_str)] if path_str else []) + list(TRANSCRIPT_CANDIDATES)
    seen: set[Path] = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        loaded = _read_transcript_file(candidate)
        if loaded:
            return loaded
    return []


def write_openclaw_compat_transcript(
    transcript: list[Any],
    path: Path = OPENCLAW_COMPAT_PATH,
) -> None:
    """Expose the current Harbor trace at the path used by legacy OpenClaw-style graders."""
    if not transcript:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "".join(
                json.dumps(row, ensure_ascii=False, default=str) + "\n"
                for row in transcript
            ),
            encoding="utf-8",
        )
    except OSError:
        # The transcript is still supplied through grade(transcript=...), so a
        # non-root verifier can continue even if it cannot write under /root.
        return
