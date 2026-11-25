"""Append-only CSV log of drafted posts."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

HEADER = [
    "timestamp",
    "platform",
    "topic",
    "tone",
    "char_count",
    "limit",
    "over_limit",
    "text",
]


def append(log_path: Path, draft) -> None:
    """Append a draft row to the CSV log, creating the file with a header."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not log_path.exists() or log_path.stat().st_size == 0
    row = [
        datetime.now(timezone.utc).isoformat(),
        draft.platform,
        draft.topic,
        draft.tone,
        draft.char_count,
        draft.limit if draft.limit is not None else "",
        "yes" if draft.over_limit else "no",
        draft.text.replace("\n", " "),
    ]
    with log_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if write_header:
            writer.writerow(HEADER)
        writer.writerow(row)
