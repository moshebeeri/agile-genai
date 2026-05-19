#!/usr/bin/env python3
"""Break down an epic in backlog.csv into smaller actionable sub-tasks.

The script looks up an epic by id (or by title substring) in backlog.csv,
generates N sub-tasks, and appends them to either backlog.csv or
current_sprint.csv.

Two backends are available:

  * deterministic (default)
      Splits the epic into N rows based on a simple template
      ("<title> — step <n>"). No external service required. Useful as a
      placeholder/skeleton an AI agent can later flesh out by editing the
      rows in-place.

  * llm
      Calls an LLM (Anthropic Claude) using the ANTHROPIC_API_KEY env var.
      Requires the `anthropic` Python SDK to be installed. Falls back to
      deterministic mode if the SDK or key is missing.

Usage:
    python3 scripts/breakdown_epic.py EPIC-001
    python3 scripts/breakdown_epic.py EPIC-001 --count 5 --target sprint
    python3 scripts/breakdown_epic.py "User onboarding" --backend llm

The script never overwrites the epic row itself; it appends new rows with
generated ids of the form <EPIC>-S1, <EPIC>-S2, ...
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKLOG = ROOT / "backlog.csv"
SPRINT = ROOT / "current_sprint.csv"

BACKLOG_COLUMNS = [
    "id", "category", "title", "description", "priority", "phase",
    "status", "estimate_hours", "owner", "agent_instructions",
]

SPRINT_COLUMNS = [
    "id", "title", "category", "status", "priority", "owner",
    "due_date", "estimate_hours", "progress_percent", "dependencies",
    "notes", "agent_instructions", "started_at", "completed_at",
    "actual_hours",
]


# ---------------------------------------------------------------------------
# CSV helpers
# ---------------------------------------------------------------------------


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return [dict(row) for row in csv.DictReader(fh)]


def write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    extras: list[str] = []
    for row in rows:
        for key in row.keys():
            if key not in columns and key not in extras:
                extras.append(key)
    header = columns + extras
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=header, quoting=csv.QUOTE_MINIMAL)
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in header})
    path.write_text(buf.getvalue(), encoding="utf-8")


# ---------------------------------------------------------------------------
# Lookup + breakdown
# ---------------------------------------------------------------------------


def find_epic(rows: list[dict], needle: str) -> dict | None:
    for row in rows:
        if row.get("id") == needle:
            return row
    needle_low = needle.lower()
    for row in rows:
        if needle_low in row.get("title", "").lower():
            return row
    return None


def deterministic_breakdown(epic: dict, count: int) -> list[dict]:
    base_id = epic.get("id", "EPIC")
    title = epic.get("title", "Untitled epic")
    description = epic.get("description", "")
    priority = epic.get("priority", "medium")
    category = epic.get("category", "Feature")
    phase = epic.get("phase", "")
    return [
        {
            "id": f"{base_id}-S{i + 1}",
            "category": category,
            "title": f"{title} — step {i + 1}",
            "description": f"Sub-task {i + 1} of {count} for epic {base_id}. {description}".strip(),
            "priority": priority,
            "phase": phase,
            "status": "pending",
            "estimate_hours": "2",
            "owner": "AI Agent",
            "agent_instructions": (
                f"Replace this placeholder with the concrete step. "
                f"Parent epic: {base_id} — {title}."
            ),
        }
        for i in range(count)
    ]


def llm_breakdown(epic: dict, count: int) -> list[dict] | None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ANTHROPIC_API_KEY not set; falling back to deterministic backend",
              file=sys.stderr)
        return None
    try:
        import anthropic  # type: ignore
    except ImportError:
        print("anthropic SDK not installed; falling back to deterministic backend",
              file=sys.stderr)
        return None

    client = anthropic.Anthropic(api_key=api_key)
    prompt = (
        "Break the following software epic into exactly "
        f"{count} concrete, actionable sub-tasks for an AI coding agent.\n\n"
        f"Epic id: {epic.get('id')}\n"
        f"Title: {epic.get('title')}\n"
        f"Description: {epic.get('description', '')}\n"
        f"Category: {epic.get('category', 'Feature')}\n\n"
        "Respond as a JSON array. Each element must have keys: "
        "title (short imperative), description (1-2 sentences), "
        "estimate_hours (integer), agent_instructions (specific guidance). "
        "Return JSON only, no prose."
    )
    msg = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(block.text for block in msg.content if block.type == "text")
    try:
        items = json.loads(text)
    except json.JSONDecodeError:
        print("LLM did not return valid JSON; falling back to deterministic backend",
              file=sys.stderr)
        return None

    base_id = epic.get("id", "EPIC")
    return [
        {
            "id": f"{base_id}-S{i + 1}",
            "category": epic.get("category", "Feature"),
            "title": str(item.get("title", f"Sub-task {i + 1}"))[:120],
            "description": str(item.get("description", "")),
            "priority": epic.get("priority", "medium"),
            "phase": epic.get("phase", ""),
            "status": "pending",
            "estimate_hours": str(item.get("estimate_hours", "2")),
            "owner": "AI Agent",
            "agent_instructions": str(item.get("agent_instructions", "")),
        }
        for i, item in enumerate(items[:count])
    ]


# ---------------------------------------------------------------------------
# Target writers
# ---------------------------------------------------------------------------


def append_to_backlog(subtasks: list[dict]) -> None:
    rows = read_csv(BACKLOG)
    existing = {r["id"] for r in rows}
    new = [s for s in subtasks if s["id"] not in existing]
    rows.extend(new)
    write_csv(BACKLOG, rows, BACKLOG_COLUMNS)


def append_to_sprint(subtasks: list[dict]) -> None:
    rows = read_csv(SPRINT)
    existing = {r["id"] for r in rows}
    converted = [
        {
            "id": s["id"],
            "title": s["title"],
            "category": s["category"],
            "status": "pending",
            "priority": s["priority"],
            "owner": s["owner"],
            "due_date": "",
            "estimate_hours": s["estimate_hours"],
            "progress_percent": "0",
            "dependencies": "",
            "notes": s.get("description", ""),
            "agent_instructions": s.get("agent_instructions", ""),
            "started_at": "",
            "completed_at": "",
            "actual_hours": "",
        }
        for s in subtasks if s["id"] not in existing
    ]
    rows.extend(converted)
    write_csv(SPRINT, rows, SPRINT_COLUMNS)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("epic", help="Epic id or title substring")
    parser.add_argument("--count", type=int, default=4, help="number of sub-tasks (default 4)")
    parser.add_argument(
        "--target", choices=["backlog", "sprint", "both"], default="backlog",
        help="where to append the generated sub-tasks (default backlog)",
    )
    parser.add_argument(
        "--backend", choices=["deterministic", "llm"], default="deterministic",
        help="how to generate sub-tasks (default deterministic)",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="print generated sub-tasks as JSON without writing to disk",
    )
    args = parser.parse_args(argv)

    backlog = read_csv(BACKLOG)
    epic = find_epic(backlog, args.epic)
    if epic is None:
        print(f"epic '{args.epic}' not found in {BACKLOG}", file=sys.stderr)
        return 1

    subtasks: list[dict] | None = None
    if args.backend == "llm":
        subtasks = llm_breakdown(epic, args.count)
    if subtasks is None:
        subtasks = deterministic_breakdown(epic, args.count)

    if args.dry_run:
        json.dump(subtasks, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    if args.target in ("backlog", "both"):
        append_to_backlog(subtasks)
    if args.target in ("sprint", "both"):
        append_to_sprint(subtasks)

    print(f"appended {len(subtasks)} sub-tasks for epic {epic['id']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
