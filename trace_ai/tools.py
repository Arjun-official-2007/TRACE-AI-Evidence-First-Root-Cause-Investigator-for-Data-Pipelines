"""Read-only evidence collection tools and EvidenceStore for TRACE AI."""

from __future__ import annotations

import csv
import json
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

from trace_ai.masking import mask
from trace_ai.schemas import Evidence


def safe_path(folder: str | Path, name: str) -> Path:
    """Resolve a path inside the incident folder, rejecting any path escape."""
    base = Path(folder).resolve()
    candidate_input = Path(name)
    if candidate_input.is_absolute():
        raise ValueError(f"Absolute path not allowed: {name}")
    target = (base / candidate_input).resolve()
    if not target.is_relative_to(base):
        raise ValueError(f"Path escapes incident folder: {name}")
    return target


def _parse_iso(ts: str) -> datetime:
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _ensure_utc(dt: datetime) -> datetime:
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def _load_dependencies(folder: str | Path) -> dict[str, list[str]]:
    dep_path = safe_path(folder, "dependencies.json")
    if not dep_path.exists():
        return {}
    text = dep_path.read_text(encoding="utf-8").strip()
    return json.loads(text) if text else {}


def load_dependencies(folder: str | Path) -> dict[str, list[str]]:
    """Load service dependency mapping from dependencies.json."""
    return _load_dependencies(folder)


def upstream_of(folder: str | Path, service: str) -> list[str]:
    """Return all upstream services of `service` across all levels, handling cycles."""
    deps = _load_dependencies(folder)
    visited: set[str] = {service}
    queue: deque[str] = deque(deps.get(service, []))
    result: list[str] = []

    while queue:
        current = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        result.append(current)
        for parent in deps.get(current, []):
            if parent not in visited:
                queue.append(parent)
    return result


def downstream_of(folder: str | Path, service: str) -> list[str]:
    """Return all downstream services affected by `service`, handling cycles."""
    deps = _load_dependencies(folder)
    reverse: dict[str, list[str]] = {}
    for child, parents in deps.items():
        for parent in parents:
            reverse.setdefault(parent, []).append(child)

    visited: set[str] = {service}
    queue: deque[str] = deque(reverse.get(service, []))
    result: list[str] = []

    while queue:
        current = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        result.append(current)
        for nxt in reverse.get(current, []):
            if nxt not in visited:
                queue.append(nxt)
    return result


def read_logs(
    folder: str | Path,
    services: list[str],
    end_time: datetime | str,
    keyword: Optional[str] = None,
    max_lines: int = 80,
) -> list[Evidence]:
    """Read masked log lines up to end_time, prioritizing errors, warnings, and recent lines."""
    end_dt = _ensure_utc(_parse_iso(end_time) if isinstance(end_time, str) else end_time)
    log_path = safe_path(folder, "logs.jsonl")
    if not log_path.exists():
        return []

    service_set = set(services) if services else None
    kw = keyword.lower() if keyword else None
    candidates: list[tuple[int, datetime, int, Evidence]] = []

    with log_path.open("r", encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, start=1):
            line = raw.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
                if not isinstance(row, dict) or not row.get("time"):
                    continue
                row_dt = _parse_iso(str(row["time"]))
            except (json.JSONDecodeError, ValueError, TypeError):
                continue

            row_service = str(row.get("service", ""))
            if service_set is not None and row_service not in service_set:
                continue
            if row_dt > end_dt:
                continue
            level = str(row.get("level", "INFO")).upper()
            message = str(row.get("message", ""))
            if kw and kw not in message.lower() and kw not in level.lower():
                continue

            priority = 0 if level in {"ERROR", "CRITICAL", "FATAL"} else (1 if level == "WARN" or level == "WARNING" else 2)
            ev = Evidence(
                id="",
                source=f"logs.jsonl:{lineno}",
                time=row_dt,
                service=row_service,
                text=mask(f"[{level}] {message}"),
            )
            candidates.append((priority, row_dt, lineno, ev))

    # Prioritize errors/warnings first, then closest to end_time (most recent first)
    candidates.sort(key=lambda item: (item[0], -item[1].timestamp(), item[2]))
    selected = [item[3] for item in candidates[:max_lines]]
    selected.sort(key=lambda ev: ev.time)
    return selected


def read_metrics(
    folder: str | Path,
    services: list[str],
    end_time: datetime | str,
) -> list[Evidence]:
    """Read masked metric records for services up to end_time."""
    end_dt = _ensure_utc(_parse_iso(end_time) if isinstance(end_time, str) else end_time)
    metrics_path = safe_path(folder, "metrics.csv")
    if not metrics_path.exists():
        return []

    service_set = set(services) if services else None
    items: list[Evidence] = []

    with metrics_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for lineno, row in enumerate(reader, start=2):
            try:
                if not row.get("time"):
                    continue
                row_dt = _parse_iso(str(row["time"]))
            except (ValueError, TypeError):
                continue

            row_service = str(row.get("service", ""))
            if service_set is not None and row_service not in service_set:
                continue
            if row_dt > end_dt:
                continue
            metric = row.get("metric", "")
            value = row.get("value", "")
            items.append(
                Evidence(
                    id="",
                    source=f"metrics.csv:{lineno}",
                    time=row_dt,
                    service=row_service,
                    text=mask(f"{metric}={value}"),
                )
            )
    items.sort(key=lambda ev: ev.time)
    return items


def read_changes(
    folder: str | Path,
    services: list[str],
    end_time: datetime | str,
) -> list[Evidence]:
    """Read masked change records for services up to end_time."""
    end_dt = _ensure_utc(_parse_iso(end_time) if isinstance(end_time, str) else end_time)
    changes_path = safe_path(folder, "changes.json")
    if not changes_path.exists():
        return []

    service_set = set(services) if services else None
    try:
        rows = json.loads(changes_path.read_text(encoding="utf-8").strip() or "[]")
    except json.JSONDecodeError:
        return []
    if not isinstance(rows, list):
        return []
    items: list[Evidence] = []

    for idx, row in enumerate(rows, start=1):
        try:
            if not isinstance(row, dict) or not row.get("time"):
                continue
            row_dt = _parse_iso(str(row["time"]))
        except (ValueError, TypeError):
            continue

        row_service = str(row.get("service", ""))
        if service_set is not None and row_service not in service_set:
            continue
        if row_dt > end_dt:
            continue
        ctype = row.get("type", "change")
        desc = row.get("description", "")
        items.append(
            Evidence(
                id="",
                source=f"changes.json:{idx}",
                time=row_dt,
                service=row_service,
                text=mask(f"[{ctype}] {desc}"),
            )
        )
    items.sort(key=lambda ev: ev.time)
    return items


def read_commits(
    folder: str | Path,
    services: list[str],
    end_time: datetime | str,
) -> list[Evidence]:
    """Read masked commit records for services up to end_time."""
    end_dt = _ensure_utc(_parse_iso(end_time) if isinstance(end_time, str) else end_time)
    commits_path = safe_path(folder, "commits.json")
    if not commits_path.exists():
        return []

    service_set = set(services) if services else None
    try:
        rows = json.loads(commits_path.read_text(encoding="utf-8").strip() or "[]")
    except json.JSONDecodeError:
        return []
    if not isinstance(rows, list):
        return []
    items: list[Evidence] = []

    for idx, row in enumerate(rows, start=1):
        try:
            if not isinstance(row, dict) or not row.get("time"):
                continue
            row_dt = _parse_iso(str(row["time"]))
        except (ValueError, TypeError):
            continue

        row_service = str(row.get("service", ""))
        if service_set is not None and row_service not in service_set:
            continue
        if row_dt > end_dt:
            continue
        commit_id = row.get("commit_id", "")
        msg = row.get("message", "")
        items.append(
            Evidence(
                id="",
                source=f"commits.json:{idx}",
                time=row_dt,
                service=row_service,
                text=mask(f"[{commit_id}] {msg}"),
            )
        )
    items.sort(key=lambda ev: ev.time)
    return items


def bad_rows(folder: str | Path) -> dict[str, int]:
    """Count skipped malformed rows per telemetry file in folder."""
    counts: dict[str, int] = {}

    log_path = safe_path(folder, "logs.jsonl")
    if log_path.exists():
        bad = 0
        with log_path.open("r", encoding="utf-8") as fh:
            for raw in fh:
                line = raw.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                    if not isinstance(row, dict) or not row.get("time"):
                        bad += 1
                        continue
                    _parse_iso(str(row["time"]))
                except (json.JSONDecodeError, ValueError, TypeError):
                    bad += 1
        if bad:
            counts["logs.jsonl"] = bad

    commits_path = safe_path(folder, "commits.json")
    if commits_path.exists():
        bad = 0
        try:
            rows = json.loads(commits_path.read_text(encoding="utf-8").strip() or "[]")
            if not isinstance(rows, list):
                bad = 1
            else:
                for row in rows:
                    try:
                        if not isinstance(row, dict) or not row.get("time"):
                            bad += 1
                            continue
                        _parse_iso(str(row["time"]))
                    except (ValueError, TypeError):
                        bad += 1
        except json.JSONDecodeError:
            bad = 1
        if bad:
            counts["commits.json"] = bad

    metrics_path = safe_path(folder, "metrics.csv")
    if metrics_path.exists():
        bad = 0
        with metrics_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                try:
                    if not row.get("time"):
                        bad += 1
                        continue
                    _parse_iso(str(row["time"]))
                except (ValueError, TypeError):
                    bad += 1
        if bad:
            counts["metrics.csv"] = bad

    changes_path = safe_path(folder, "changes.json")
    if changes_path.exists():
        bad = 0
        text = changes_path.read_text(encoding="utf-8").strip()
        if text:
            try:
                rows = json.loads(text)
                if not isinstance(rows, list):
                    bad = 1
                else:
                    for row in rows:
                        try:
                            if not isinstance(row, dict) or not row.get("time"):
                                bad += 1
                                continue
                            _parse_iso(str(row["time"]))
                        except (ValueError, TypeError):
                            bad += 1
            except json.JSONDecodeError:
                bad = 1
        if bad:
            counts["changes.json"] = bad

    return counts


def missing_sources(
    folder: str | Path,
    services: list[str],
    end_time: datetime | str,
) -> list[str]:
    """Describe absent, empty, or malformed telemetry. An empty changes list ([]) is valid data."""
    notes: list[str] = []
    unusable: set[str] = set()
    for name in ("logs.jsonl", "metrics.csv", "changes.json", "dependencies.json"):
        path = safe_path(folder, name)
        if not path.exists():
            state = "absent"
        else:
            lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
            header_only = name == "metrics.csv" and len(lines) == 1
            state = "empty" if not lines or header_only else ""
        if state:
            unusable.add(name)
            notes.append(f"Missing data: {name} is {state}.")
    for filename, count in bad_rows(folder).items():
        noun = "row" if count == 1 else "rows"
        notes.append(f"{count} bad {noun} skipped in {filename}.")
    if "logs.jsonl" not in unusable:
        for service in services:
            if not read_logs(folder, [service], end_time, max_lines=1):
                notes.append(mask(f"Missing data: no logs for service {service}."))
    return notes


class EvidenceStore:
    """In-memory store assigning sequential E-001... IDs and deduplicating records."""

    def __init__(self) -> None:
        self._items: list[Evidence] = []
        self._by_id: dict[str, Evidence] = {}
        self._seen_keys: set[tuple[str, str, str]] = set()

    def add(self, items: Evidence | list[Evidence]) -> list[Evidence]:
        batch = [items] if isinstance(items, Evidence) else items
        added: list[Evidence] = []
        for item in batch:
            key = (item.source, item.service, item.text)
            if key in self._seen_keys:
                continue
            self._seen_keys.add(key)
            new_id = f"E-{len(self._items) + 1:03d}"
            stored = item.model_copy(update={"id": new_id, "text": mask(item.text)})
            self._items.append(stored)
            self._by_id[new_id] = stored
            added.append(stored)
        return added

    def get(self, evidence_id: str) -> Optional[Evidence]:
        return self._by_id.get(evidence_id)

    def exists(self, evidence_id: str) -> bool:
        return evidence_id in self._by_id

    def all(self) -> list[Evidence]:
        return list(self._items)


ALLOWED_TOOLS: dict[str, Callable[..., list[Evidence]]] = {
    "read_logs": read_logs,
    "read_metrics": read_metrics,
    "read_changes": read_changes,
    "read_commits": read_commits,
}


def run_tool(name: str, args: dict[str, Any]) -> list[Evidence]:
    """Execute an allowlisted read-only tool, rejecting any unknown tool name."""
    if name not in ALLOWED_TOOLS:
        raise ValueError(f"Unknown or disallowed tool: {name}")
    func = ALLOWED_TOOLS[name]
    return func(**args)
