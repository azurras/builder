#!/usr/bin/env python3
"""Shared helpers for Builder hub workflow scripts."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
import re
import subprocess
import sys
from typing import NamedTuple


# Specs and reports are named YYYY-MM-DD-HH-MM-slug.md; older records omit the HH-MM time.
DATED_FILE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})(?:-(?P<time>(?:[01]\d|2[0-3])-[0-5]\d))?-(?P<slug>.+)\.md$")

STATUS_VALUES = (
    "proposed",
    "active",
    "blocked",
    "in-review",
    "ready-to-close",
    "closed",
)


def resolve_root(root: str | Path = ".") -> Path:
    return Path(root).expanduser().resolve()


def today_local() -> dt.date:
    return dt.datetime.now().astimezone().date()


def timestamp_local() -> str:
    return dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")


def slugify(value: str, fallback: str = "artifact", max_length: int = 80) -> str:
    normalized = value.lower().encode("ascii", "ignore").decode("ascii")
    normalized = re.sub(r"[^a-z0-9]+", "-", normalized)
    normalized = re.sub(r"-{2,}", "-", normalized).strip("-")
    return normalized[:max_length].strip("-") or fallback


def dated_markdown_path(root: Path, directory: str, title: str, date: dt.date | None = None) -> Path:
    artifact_date = date or today_local()
    return root / directory / f"{artifact_date.isoformat()}-{slugify(title)}.md"


def read_stdin_text() -> str:
    """Standard input decoded as UTF-8 whatever the console code page, without a leading byte-order mark."""
    return sys.stdin.buffer.read().decode("utf-8-sig")


def read_body_text(body_file: str | None) -> str:
    """The --body-file contents when given, otherwise standard input; UTF-8 either way, without a byte-order mark.

    A file avoids shell quoting entirely, which matters for Markdown with backticks, quotes and dollar signs.
    """
    if body_file is None:
        return read_stdin_text()
    return Path(body_file).read_bytes().decode("utf-8-sig")


BODY_FILE_HELP = "Read the body from this UTF-8 file instead of standard input."


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> Path:
    """Write content with LF line endings on every platform, whatever endings the input used.

    Text mode on Windows would turn each "\\n" into "\\r\\n", so a body that already used CRLF
    would be stored with doubled carriage returns.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    path.write_text(normalized.rstrip() + "\n", encoding="utf-8", newline="\n")
    return path


def first_heading(path: Path) -> str:
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    except UnicodeDecodeError:
        return path.stem
    return path.stem


def list_markdown(root: Path, directory: str) -> list[Path]:
    target = root / directory
    if not target.exists():
        return []
    return sorted(path for path in target.glob("*.md") if path.is_file())


class DatedFile(NamedTuple):
    """A spec or report filename; time is `HH:MM`, or None for an older name without one."""

    date: str
    time: str | None
    slug: str


def parse_dated_file(path: Path) -> DatedFile | None:
    match = DATED_FILE_RE.match(path.name)
    if not match:
        return None
    filename_time = match.group("time")
    clock_time = filename_time.replace("-", ":") if filename_time else None
    return DatedFile(match.group("date"), clock_time, match.group("slug"))


def relative_link(from_file: Path, to_file: Path) -> str:
    return to_file.relative_to(from_file.parent).as_posix()


def git_output(repo: Path, *args: str) -> tuple[int, str, str]:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def extract_status(markdown: str) -> str | None:
    patterns = (
        r"(?im)^-\s*\*\*Status:\*\*\s*`?([a-z-]+)`?\s*$",
        r"(?im)^-\s*Status:\s*`?([a-z-]+)`?\s*$",
        r"(?im)^Status:\s*`?([a-z-]+)`?\s*$",
        r"(?im)^##\s+Status\s*\n+([a-z-]+)\s*$",
    )
    for pattern in patterns:
        match = re.search(pattern, markdown)
        if match:
            return match.group(1).strip().lower()
    return None


def markdown_links(markdown: str) -> list[str]:
    """Return link targets in prose; code fences and inline code spans are not links."""
    prose_without_fences = re.sub(r"^```.*?^```", "", markdown, flags=re.MULTILINE | re.DOTALL)
    prose_without_code = re.sub(r"`[^`\n]*`", "", prose_without_fences)
    return re.findall(r"\[[^\]]+\]\(([^)]+)\)", prose_without_code)
