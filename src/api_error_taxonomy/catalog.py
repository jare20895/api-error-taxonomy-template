"""An error catalog: each entry has a stable code, an HTTP status, a title, a description, and whether a retry can help.

The rules here are the template's defaults. Change them to match your API conventions and keep the change in review.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

CODE = re.compile(r"^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$")
# Statuses where a retry can reasonably succeed without changing the request.
RETRYABLE_STATUSES = frozenset({408, 425, 429, 500, 502, 503, 504})
REQUIRED = ("code", "http_status", "title", "description", "retryable")


class CatalogError(ValueError):
    pass


@dataclass(frozen=True)
class Entry:
    code: str
    http_status: int
    title: str
    description: str
    retryable: bool


def load(path: Path) -> list[Entry]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CatalogError(f"cannot read {path}: {exc}") from exc
    if not isinstance(data, list):
        raise CatalogError("the catalog must be a JSON array of error entries")
    return [_entry(item, i) for i, item in enumerate(data)]


def _entry(item: object, index: int) -> Entry:
    where = f"entry {index}"
    if not isinstance(item, dict):
        raise CatalogError(f"{where} must be an object")
    for key in REQUIRED:
        if key not in item:
            raise CatalogError(f"{where} is missing {key!r}")
    status = item["http_status"]
    if not isinstance(status, int) or isinstance(status, bool):
        raise CatalogError(f"{where}: http_status must be a whole number")
    if not isinstance(item["retryable"], bool):
        raise CatalogError(f"{where}: retryable must be true or false")
    return Entry(str(item["code"]), status, str(item["title"]), str(item["description"]), item["retryable"])


def check(entries: list[Entry]) -> list[str]:
    problems: list[str] = []
    seen: dict[str, int] = {}
    for i, e in enumerate(entries):
        where = f"{e.code or f'entry {i}'}"
        if not CODE.match(e.code):
            problems.append(f"{where}: code must be UPPER_SNAKE_CASE")
        if e.code in seen:
            problems.append(f"{where}: code is used twice (entries {seen[e.code]} and {i})")
        seen.setdefault(e.code, i)
        if not 400 <= e.http_status <= 599:
            problems.append(f"{where}: http_status {e.http_status} is not a client or server error (4xx or 5xx)")
        if e.retryable and e.http_status not in RETRYABLE_STATUSES:
            problems.append(f"{where}: marked retryable but {e.http_status} does not usually succeed on retry")
        if not e.title.strip():
            problems.append(f"{where}: title is empty")
        if not e.description.strip():
            problems.append(f"{where}: description is empty")
    return problems


def render(entries: list[Entry]) -> str:
    lines = [
        "# API error codes",
        "",
        "| Code | HTTP | Retry | Title | Description |",
        "| --- | ---: | --- | --- | --- |",
    ]
    for e in sorted(entries, key=lambda x: x.code):
        retry = "yes" if e.retryable else "no"
        lines.append(f"| `{e.code}` | {e.http_status} | {retry} | {e.title} | {e.description} |")
    lines.append("")
    return "\n".join(lines)
