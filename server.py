#!/usr/bin/env python3
"""Agile GenAI local server.

Zero-dependency (Python stdlib only) HTTP server that:
  * Serves the dashboard (index.html, CSVs, JSON) so fetch() works.
  * Exposes a small REST API the dashboard / external agents can call to
    persist task changes back to the CSV files (so the on-disk CSV is the
    source of truth, not just localStorage).
  * Returns proper Last-Modified headers so the dashboard's live-reload
    polling can detect external CSV edits.

Run from the project root:
    python3 server.py [--port 8765] [--dir .]

REST endpoints (all relative to /api):
    GET  /api/tasks                       -> current_sprint.csv as JSON list
    POST /api/tasks                       -> append a new task row
    PUT  /api/tasks/<id>                  -> update fields on an existing row
    DELETE /api/tasks/<id>                -> remove a row
    POST /api/tasks/bulk                  -> replace the entire CSV with the
                                             posted JSON list (used by the
                                             dashboard "Save to disk" button)
    GET  /api/backlog                     -> backlog.csv as JSON list
    POST /api/backlog                     -> append a new backlog row
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import sys
import threading
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# CSV helpers
# ---------------------------------------------------------------------------

CSV_LOCK = threading.Lock()

SPRINT_COLUMNS = [
    "id", "title", "category", "status", "priority", "owner",
    "due_date", "estimate_hours", "progress_percent", "dependencies",
    "notes", "agent_instructions", "started_at", "completed_at",
    "actual_hours",
]

BACKLOG_COLUMNS = [
    "id", "category", "title", "description", "priority", "phase",
    "status", "estimate_hours", "owner", "agent_instructions",
]


def _read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return [{k: (v if v is not None else "") for k, v in row.items()} for row in reader]


def _write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    # Union of declared columns and any extras present in rows, preserving order
    extras = []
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


def _load_sprint(root: Path) -> list[dict]:
    return _read_csv(root / "current_sprint.csv")


def _save_sprint(root: Path, rows: list[dict]) -> None:
    _write_csv(root / "current_sprint.csv", rows, SPRINT_COLUMNS)


def _load_backlog(root: Path) -> list[dict]:
    return _read_csv(root / "backlog.csv")


def _save_backlog(root: Path, rows: list[dict]) -> None:
    _write_csv(root / "backlog.csv", rows, BACKLOG_COLUMNS)


# ---------------------------------------------------------------------------
# HTTP handler
# ---------------------------------------------------------------------------


def _json_response(handler: "Handler", status: int, payload) -> None:
    body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def _read_json_body(handler: "Handler"):
    length = int(handler.headers.get("Content-Length", "0") or 0)
    if not length:
        return None
    raw = handler.rfile.read(length)
    try:
        return json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON body: {exc}") from exc


class Handler(SimpleHTTPRequestHandler):
    server_version = "AgileGenAI/1.0"
    root: Path = Path(".")

    # -- routing ----------------------------------------------------------

    def do_GET(self):  # noqa: N802 (stdlib API)
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            return self._handle_api("GET", path)
        return super().do_GET()

    def do_POST(self):  # noqa: N802
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            return self._handle_api("POST", path)
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED)

    def do_PUT(self):  # noqa: N802
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            return self._handle_api("PUT", path)
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED)

    def do_DELETE(self):  # noqa: N802
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            return self._handle_api("DELETE", path)
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED)

    # -- helpers ----------------------------------------------------------

    def end_headers(self):
        # Permissive CORS so the dashboard can be opened from anywhere
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self.end_headers()

    # -- API dispatch -----------------------------------------------------

    def _handle_api(self, method: str, path: str) -> None:
        try:
            with CSV_LOCK:
                if path == "/api/tasks":
                    return self._tasks_collection(method)
                if path.startswith("/api/tasks/"):
                    rest = path[len("/api/tasks/"):]
                    if rest == "bulk":
                        return self._tasks_bulk(method)
                    return self._tasks_item(method, rest)
                if path == "/api/backlog":
                    return self._backlog_collection(method)
            self.send_error(HTTPStatus.NOT_FOUND, "unknown endpoint")
        except ValueError as exc:
            _json_response(self, HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:  # surface server errors as JSON
            _json_response(self, HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    # /api/tasks
    def _tasks_collection(self, method: str) -> None:
        if method == "GET":
            return _json_response(self, HTTPStatus.OK, _load_sprint(self.root))
        if method == "POST":
            payload = _read_json_body(self) or {}
            if "id" not in payload:
                raise ValueError("missing 'id'")
            rows = _load_sprint(self.root)
            if any(r["id"] == payload["id"] for r in rows):
                raise ValueError(f"task {payload['id']} already exists")
            rows.append(payload)
            _save_sprint(self.root, rows)
            return _json_response(self, HTTPStatus.CREATED, payload)
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED)

    # /api/tasks/<id>
    def _tasks_item(self, method: str, task_id: str) -> None:
        rows = _load_sprint(self.root)
        idx = next((i for i, r in enumerate(rows) if r["id"] == task_id), -1)
        if idx < 0:
            _json_response(self, HTTPStatus.NOT_FOUND, {"error": f"task {task_id} not found"})
            return
        if method == "GET":
            return _json_response(self, HTTPStatus.OK, rows[idx])
        if method == "PUT":
            patch = _read_json_body(self) or {}
            rows[idx].update(patch)
            _save_sprint(self.root, rows)
            return _json_response(self, HTTPStatus.OK, rows[idx])
        if method == "DELETE":
            removed = rows.pop(idx)
            _save_sprint(self.root, rows)
            return _json_response(self, HTTPStatus.OK, removed)
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED)

    # /api/tasks/bulk
    def _tasks_bulk(self, method: str) -> None:
        if method != "POST":
            self.send_error(HTTPStatus.METHOD_NOT_ALLOWED)
            return
        payload = _read_json_body(self)
        if not isinstance(payload, list):
            raise ValueError("bulk endpoint expects a JSON list of task rows")
        _save_sprint(self.root, payload)
        _json_response(self, HTTPStatus.OK, {"saved": len(payload)})

    # /api/backlog
    def _backlog_collection(self, method: str) -> None:
        if method == "GET":
            return _json_response(self, HTTPStatus.OK, _load_backlog(self.root))
        if method == "POST":
            payload = _read_json_body(self) or {}
            if "id" not in payload:
                raise ValueError("missing 'id'")
            rows = _load_backlog(self.root)
            if any(r["id"] == payload["id"] for r in rows):
                raise ValueError(f"backlog task {payload['id']} already exists")
            rows.append(payload)
            _save_backlog(self.root, rows)
            return _json_response(self, HTTPStatus.CREATED, payload)
        self.send_error(HTTPStatus.METHOD_NOT_ALLOWED)


# ---------------------------------------------------------------------------
# entrypoint
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Agile GenAI local dashboard server")
    parser.add_argument("--port", type=int, default=8765, help="port to bind (default 8765)")
    parser.add_argument("--host", default="127.0.0.1", help="host/interface to bind (default 127.0.0.1)")
    parser.add_argument("--dir", default=".", help="project directory containing CSVs (default cwd)")
    args = parser.parse_args(argv)

    root = Path(args.dir).resolve()
    if not (root / "index.html").exists():
        print(f"warning: {root}/index.html not found — server still starts", file=sys.stderr)

    os.chdir(root)
    Handler.root = root

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Agile GenAI server running at http://{args.host}:{args.port}")
    print(f"Serving from: {root}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nshutting down")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
