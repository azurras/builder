"""Record local command and HTTP observations for Builder verification."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import datetime as dt
import json
from pathlib import Path
import re
import subprocess
import time
import urllib.error
import urllib.request

COLLAPSE_AFTER_LINES = 30


def fenced(text: str, language: str) -> str:
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    block = f"{fence}{language}\n{text}\n{fence}"
    if text.count("\n") + 1 <= COLLAPSE_AFTER_LINES:
        return block
    return f"<details><summary>{text.count(chr(10)) + 1} lines</summary>\n\n{block}\n\n</details>"


@dataclass(frozen=True)
class EvidenceState:
    revision: str | None = None
    all_passed: bool = True

    @property
    def single_candidate(self) -> bool:
        return self.revision not in (None, "mixed", "unknown")

    @property
    def complete(self) -> bool:
        return self.single_candidate and self.all_passed

    def observe(self, revision: str | None, passed: bool) -> EvidenceState:
        if self.revision == "unknown" or not isinstance(revision, str) or not re.fullmatch("[0-9a-f]{7,64}", revision):
            identity = "unknown"
        elif self.revision is not None and self.revision != revision:
            identity = "mixed"
        else:
            identity = revision
        return EvidenceState(identity, self.all_passed and passed is True)


MAX_OUTPUT_CHARACTERS = 20_000
CRITERION_ID_RE = re.compile(r"(?i)^AC-(\d+)$")
SECRET_HEADERS = {"authorization", "cookie", "set-cookie", "proxy-authorization", "x-api-key"}
SECRET_PATTERNS = (
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]+"), "[REDACTED_TOKEN]"),
    (re.compile(r"\bgh[opsur]_[A-Za-z0-9]{16,}"), "[REDACTED_TOKEN]"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"), "[REDACTED_JWT]"),
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]+"), "Bearer [REDACTED]"),
    (re.compile(r"(?i)\b(mongodb(?:\+srv)?|postgres(?:ql)?)://[^/\s@]+@"), r"\1://[REDACTED]@"),
    (re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)(\s*[=:]\s*)[^\s,;&\"]+"), r"\1\2[REDACTED]"),
)


@dataclass(frozen=True)
class RecordedCase:
    case: str
    kind: str
    started_at: str
    elapsed_ms: int
    sent: str
    received: str
    passed: bool
    expectation: str
    working_directory: str
    candidate_commit: str | None
    criteria: tuple[str, ...] = ()


def parse_criteria(raw_criteria: list[str]) -> tuple[str, ...]:
    normalized: list[str] = []
    seen: set[str] = set()
    for raw_criterion in raw_criteria:
        match = CRITERION_ID_RE.fullmatch(raw_criterion.strip())
        if not match:
            raise ValueError(f"--ac must match AC-<number>, not {raw_criterion!r}")
        criterion_id = f"AC-{int(match.group(1))}"
        if criterion_id not in seen:
            seen.add(criterion_id)
            normalized.append(criterion_id)
    return tuple(normalized)


def masked(text: str) -> str:
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def bounded(text: str) -> str:
    if len(text) <= MAX_OUTPUT_CHARACTERS:
        return text
    return text[:MAX_OUTPUT_CHARACTERS] + f"\n... [{len(text) - MAX_OUTPUT_CHARACTERS} more characters not recorded]"


def candidate_commit_of(checkout: Path) -> str | None:
    completed = subprocess.run(["git", "rev-parse", "HEAD"], cwd=checkout, capture_output=True, text=True,
                               timeout=30, check=False)
    return completed.stdout.strip() if completed.returncode == 0 else None


def now_stamp() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def record_command(case: str, command: list[str], working_directory: Path, expected_exit_code: int,
                   timeout_seconds: float, criteria: tuple[str, ...] = (),
                   *, expected_output: str | None = None) -> RecordedCase:
    started_at, started = now_stamp(), time.monotonic()
    try:
        completed = subprocess.run(command, cwd=working_directory, capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", timeout=timeout_seconds, check=False)
        exit_code, stdout, stderr = completed.returncode, completed.stdout, completed.stderr
    except subprocess.TimeoutExpired as error:
        exit_code = None
        stdout = error.stdout if isinstance(error.stdout, str) else ""
        stderr = f"timed out after {timeout_seconds:g} seconds"
    except OSError as error:
        exit_code, stdout, stderr = None, "", f"could not start: {error}"
    elapsed_ms = int((time.monotonic() - started) * 1000)
    received = f"exit code: {exit_code if exit_code is not None else 'none'}\n--- stdout ---\n{stdout.rstrip()}"
    if stderr.strip():
        received += f"\n--- stderr ---\n{stderr.rstrip()}"
    expectation = f"exit code {expected_exit_code}"
    matches = exit_code == expected_exit_code
    if expected_output is not None:
        expectation += f" and output containing {masked(expected_output)!r}"
        matches = matches and (expected_output in stdout or expected_output in stderr)
    return RecordedCase(case, "command", started_at, elapsed_ms, masked(subprocess.list2cmdline(command)),
                        masked(bounded(received)), matches,
                        expectation, str(working_directory), candidate_commit_of(working_directory),
                        criteria)


def record_http(case: str, method: str, url: str, headers: dict[str, str], body: str | None,
                expected_status: int | None, expected_text: str | None, checkout: Path,
                timeout_seconds: float, criteria: tuple[str, ...] = ()) -> RecordedCase:
    request = urllib.request.Request(url, method=method, headers=headers,
                                     data=body.encode("utf-8") if body is not None else None)
    shown_headers = "".join(f"{name}: {'[REDACTED]' if name.lower() in SECRET_HEADERS else value}\n"
                            for name, value in headers.items())
    sent = f"{method} {url}\n{shown_headers}" + (f"\n{body}" if body is not None else "")
    started_at, started = now_stamp(), time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:  # noqa: S310 - local candidate URL
            status, reason, response_headers = response.status, response.reason, response.headers
            response_body = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as error:
        status, reason, response_headers = error.code, error.reason, error.headers
        response_body = error.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        status, reason, response_headers, response_body = None, str(error), {}, ""
    elapsed_ms = int((time.monotonic() - started) * 1000)
    header_lines = "".join(f"{name}: {'[REDACTED]' if name.lower() in SECRET_HEADERS else value}\n"
                           for name, value in response_headers.items())
    received = f"HTTP {status if status is not None else 'no response'} {reason}\n{header_lines}\n{response_body}"
    status_ok = (status == expected_status) if expected_status is not None else (status is not None and status < 400)
    text_ok = expected_text is None or expected_text in response_body
    expectation = (f"status {expected_status}" if expected_status is not None else "status below 400") + (
        f" and body containing {expected_text!r}" if expected_text is not None else "")
    return RecordedCase(case, "http", started_at, elapsed_ms, masked(sent.rstrip()), masked(bounded(received.rstrip())),
                        status_ok and text_ok, expectation, str(checkout), candidate_commit_of(checkout), criteria)


def append_case(evidence_file: Path, recorded_case: RecordedCase) -> None:
    evidence_file.parent.mkdir(parents=True, exist_ok=True)
    with evidence_file.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(asdict(recorded_case)) + "\n")


def read_cases(evidence_file: Path) -> list[RecordedCase]:
    cases: list[RecordedCase] = []
    for line in evidence_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        raw_case = json.loads(line)
        raw_criteria = raw_case.get("criteria")
        raw_case["criteria"] = tuple(raw_criteria) if raw_criteria else ()
        cases.append(RecordedCase(**raw_case))
    return cases
