#!/usr/bin/env python3
"""Claude Code PreToolUse hook that rejects a small set of destructive commands."""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path(os.environ.get("CLAUDE_HOOK_LOG", "~/.claude/hooks/blocked.log")).expanduser()

PATTERNS = (
    (re.compile(r"\brm\s+(?:-[A-Za-z]*f[A-Za-z]*\s+|--force\s+)[^\n]+", re.I), "rm -rf"),
    (re.compile(r"\bDROP\s+TABLE\b", re.I), "DROP TABLE"),
    (re.compile(r"\bTRUNCATE(?:\s+TABLE)?\b", re.I), "TRUNCATE"),
    (re.compile(r"\bgit\s+push\b[^\n]*\s--force(?:-with-lease)?\b", re.I), "git push --force"),
)


def command_from(payload: dict) -> str:
    tool_input = payload.get("tool_input") or payload.get("input") or {}
    if isinstance(tool_input, dict):
        command = tool_input.get("command", "")
        return command if isinstance(command, str) else ""
    return ""


def blocked_reason(command: str) -> str | None:
    for pattern, label in PATTERNS:
        if pattern.search(command):
            return label
    # Only block DELETE when no WHERE appears anywhere in the statement.
    for statement in re.split(r";\s*", command):
        if re.search(r"\bDELETE\s+FROM\b", statement, re.I) and not re.search(r"\bWHERE\b", statement, re.I):
            return "DELETE FROM without WHERE"
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return 0
    command = command_from(payload)
    reason = blocked_reason(command)
    if not reason:
        return 0
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "attempted_command": command,
        "project_path": payload.get("cwd") or os.getcwd(),
        "reason": reason,
    }
    with LOG_PATH.open("a", encoding="utf-8") as log:
        log.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Blocked destructive command ({reason}). Review it and use a safer, scoped alternative.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
