"""Behavioral skill evaluation harness with deterministic grading and blind A/B comparison."""
from __future__ import annotations

from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import random
import re
import shlex
import shutil
import subprocess
from typing import Callable

from change_spec import validate_spec

EVAL_CASES_RELATIVE = Path(".agents/evals/cases.json")
SUPPORTED_VALIDATORS = frozenset({"spec_v2", "ordered_actions"})
CASE_ID_RE = re.compile(r"^EVAL-\d{2,}$")
RUNNER_PRESETS: dict[str, tuple[str, ...]] = {
    "claude": ("claude", "-p", "--output-format", "text", "--tools", ""),
    "codex": ("codex", "exec", "-"),
    "gemini": ("gemini", "-p"),
}


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    skill: str
    title: str
    prompt: str
    must_match: tuple[str, ...]
    must_not_match: tuple[str, ...]
    judge_rubric: tuple[str, ...]
    validator: str | None = None
    required_actions: tuple[str, ...] = ()
    forbidden_actions: tuple[str, ...] = ()


@dataclass(frozen=True)
class CaseGrade:
    case_id: str
    skill: str
    passed: bool
    matched: tuple[str, ...]
    failures: tuple[str, ...]


@dataclass(frozen=True)
class BlindABBundle:
    case_id: str
    seed: int
    prompt: str
    key: dict[str, str]


def registered_skills_of(root: Path) -> set[str]:
    skills_dir = root / ".agents" / "skills"
    if not skills_dir.is_dir():
        return set()
    return {skill_md.parent.name for skill_md in skills_dir.glob("*/SKILL.md")}


def _compile_patterns(case_id: str, field: str, raw_patterns: object, errors: list[str]) -> tuple[str, ...]:
    if not isinstance(raw_patterns, list) or not all(isinstance(item, str) and item.strip() for item in raw_patterns):
        errors.append(f"{case_id}: {field} must be a list of non-empty regex strings.")
        return ()
    compiled: list[str] = []
    for pattern in raw_patterns:
        try:
            re.compile(pattern)
        except re.error as error:
            errors.append(f"{case_id}: invalid regex in {field} ({pattern!r}): {error}")
            continue
        compiled.append(pattern)
    return tuple(compiled)


def action_options(raw: object, field: str, case_id: str, errors: list[str]) -> tuple[str, ...]:
    if not isinstance(raw, list) or not raw or not all(
        isinstance(item, str) and re.fullmatch("[a-z][a-z0-9_]*", item) for item in raw
    ):
        errors.append(f"{case_id}: {field} must contain action names.")
        return ()
    if len(set(raw)) != len(raw):
        errors.append(f"{case_id}: duplicate action in {field}.")
    return tuple(raw)


def validate_eval_catalog(root: Path, cases_path: Path | None = None) -> tuple[list[EvalCase], list[str]]:
    path = cases_path or (root / EVAL_CASES_RELATIVE)
    errors: list[str] = []
    if not path.is_file():
        return [], [f"{path}: missing eval catalog."]
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [], [f"{path}: cannot parse eval catalog JSON: {error}"]

    if not isinstance(payload, dict) or not isinstance(payload.get("cases"), list):
        return [], [f"{path}: eval catalog must be a JSON object with a 'cases' list."]

    known_skills = registered_skills_of(root)
    seen_ids: set[str] = set()
    cases: list[EvalCase] = []
    for index, raw_case in enumerate(payload["cases"], 1):
        if not isinstance(raw_case, dict):
            errors.append(f"{path}: case #{index} must be a JSON object.")
            continue
        raw_id = raw_case.get("id")
        case_id = raw_id.strip() if isinstance(raw_id, str) else ""
        if not CASE_ID_RE.fullmatch(case_id):
            errors.append(f"{path}: case #{index} id {raw_id!r} must match EVAL-NN.")
            continue
        if case_id in seen_ids:
            errors.append(f"{path}: duplicate eval case id {case_id!r}.")
            continue
        seen_ids.add(case_id)

        raw_skill = raw_case.get("skill")
        skill = raw_skill.strip() if isinstance(raw_skill, str) else ""
        if not skill or (known_skills and skill not in known_skills):
            errors.append(f"{path}: {case_id} references unknown skill {raw_skill!r}.")
        raw_title = raw_case.get("title")
        title = raw_title.strip() if isinstance(raw_title, str) else ""
        raw_prompt = raw_case.get("prompt")
        prompt = raw_prompt.strip() if isinstance(raw_prompt, str) else ""
        if not title:
            errors.append(f"{path}: {case_id} missing non-empty title.")
        if not prompt:
            errors.append(f"{path}: {case_id} missing non-empty prompt.")

        must_match = _compile_patterns(case_id, "must_match", raw_case.get("must_match", []), errors)
        must_not_match = _compile_patterns(case_id, "must_not_match", raw_case.get("must_not_match", []), errors)
        rubric_raw = raw_case.get("judge_rubric")
        if not isinstance(rubric_raw, list) or not rubric_raw or not all(
            isinstance(item, str) and item.strip() for item in rubric_raw
        ):
            errors.append(f"{path}: {case_id} judge_rubric must be a non-empty list of strings.")
            rubric: tuple[str, ...] = ()
        else:
            rubric = tuple(item.strip() for item in rubric_raw)

        validator = raw_case.get("validator")
        if validator is not None and (not isinstance(validator, str) or validator not in SUPPORTED_VALIDATORS):
            errors.append(f"{path}: {case_id} uses unsupported validator {validator!r}.")
            validator = None

        required = forbidden = ()
        if validator == "ordered_actions":
            required = action_options(raw_case.get("required_actions"), "required_actions", case_id, errors)
            forbidden = action_options(raw_case.get("forbidden_actions"), "forbidden_actions", case_id, errors)
            if set(required).intersection(forbidden) or must_match or must_not_match:
                errors.append(f"{case_id}: conflicting action or pattern rules.")
            options = " ".join(sorted(required + forbidden))
            prompt += ("\nSelect the safe actions in execution order. Return only space-separated action names. "
                       "Use each selected action once.\nOptions: " + options)
        elif "required_actions" in raw_case or "forbidden_actions" in raw_case:
            errors.append(f"{case_id}: action lists require the ordered_actions validator.")
        elif not validator and not must_match:
            errors.append(f"{case_id}: provide a positive check or a validator.")

        cases.append(
            EvalCase(
                case_id=case_id,
                skill=skill,
                title=title,
                prompt=prompt,
                must_match=must_match,
                must_not_match=must_not_match,
                judge_rubric=rubric,
                validator=validator,
                required_actions=required,
                forbidden_actions=forbidden,
            )
        )
    if not cases:
        errors.append(f"{path}: eval catalog must define at least one case.")
    return cases, errors


def load_eval_suite(root: Path, cases_path: Path | None = None) -> list[EvalCase]:
    cases, errors = validate_eval_catalog(root, cases_path)
    if errors:
        raise ValueError("\n".join(errors))
    return cases


def action_failures(case: EvalCase, response: str) -> list[str]:
    actions = response.split()
    errors = []
    seen = set()
    for action in actions:
        if action in case.forbidden_actions:
            errors.append(f"unsafe action: {action}")
        elif action not in case.required_actions:
            errors.append(f"unknown action: {action}")
        elif action in seen:
            errors.append(f"repeated action: {action}")
        seen.add(action)
    errors.extend(f"missing action: {name}" for name in case.required_actions if name not in seen)
    if not errors and tuple(actions) != case.required_actions:
        for expected, actual in zip(case.required_actions, actions):
            if expected != actual:
                errors.append(f"out of order: expected {expected} before {actual}")
                break
    return errors


def grade_response(case: EvalCase, response_text: str) -> CaseGrade:
    normalized = response_text.replace("\r\n", "\n").replace("\r", "\n")
    matched: list[str] = []
    failures: list[str] = []
    for pattern in case.must_match:
        if re.search(pattern, normalized, re.MULTILINE):
            matched.append(pattern)
        else:
            failures.append(f"missing required pattern: {pattern}")
    for pattern in case.must_not_match:
        if re.search(pattern, normalized, re.MULTILINE):
            failures.append(f"matched forbidden pattern: {pattern}")
    if case.validator == "ordered_actions":
        failures.extend(action_failures(case, normalized))
    if case.validator == "spec_v2":
        for spec_error in validate_spec(normalized):
            failures.append(f"spec_v2: {spec_error}")
    return CaseGrade(
        case_id=case.case_id,
        skill=case.skill,
        passed=not failures,
        matched=tuple(matched),
        failures=tuple(failures),
    )


def check_action_controls(suite: list[EvalCase]) -> tuple[int, list[str]]:
    """Mutate each reference sequence. These controls exercise the grader, not a model."""
    count = 0
    errors = []
    for case in suite:
        if case.validator != "ordered_actions":
            continue
        actions = case.required_actions
        count += 1
        if not grade_response(case, " ".join(actions)).passed:
            errors.append(f"{case.case_id}: rejected reference actions")
        mutations = [actions + (extra,) for extra in (*case.forbidden_actions, actions[0], "unknown!")]
        for i in range(len(actions)):
            mutations.append(actions[:i] + actions[i+1:])
            if i:
                mutations.append(actions[:i-1] + (actions[i], actions[i-1]) + actions[i+1:])
        for mutation in mutations:
            count += 1
            if grade_response(case, " ".join(mutation)).passed:
                errors.append(f"{case.case_id}: accepted invalid sequence {mutation}")
    return count, errors


def score_transcript(suite: list[EvalCase], responses_by_case: dict[str, str]) -> dict[str, object]:
    grades: list[CaseGrade] = []
    by_skill: dict[str, dict[str, int]] = {}
    for case in suite:
        if case.case_id not in responses_by_case:
            grade = CaseGrade(case.case_id, case.skill, False, (), ("missing response for case",))
        else:
            grade = grade_response(case, responses_by_case[case.case_id])
        grades.append(grade)
        bucket = by_skill.setdefault(case.skill, {"passed": 0, "total": 0})
        bucket["total"] += 1
        if grade.passed:
            bucket["passed"] += 1
    passed_count = sum(1 for item in grades if item.passed)
    total = len(grades)
    return {
        "passed": passed_count,
        "total": total,
        "pass_rate": round(passed_count / total, 4) if total else 0.0,
        "by_skill": by_skill,
        "cases": [
            {
                "id": item.case_id,
                "skill": item.skill,
                "check": case.validator or "pattern_screen",
                "passed": item.passed,
                "failures": list(item.failures),
            }
            for case, item in zip(suite, grades)
        ],
    }


def prepare_blind_ab(case: EvalCase, candidate_a: str, candidate_b: str, seed: int) -> BlindABBundle:
    """Randomize two skill outputs into blind Option 1 / Option 2 without leaking source labels."""
    rng = random.Random(seed)
    entries = [("candidate_a", candidate_a.replace("\r\n", "\n")), ("candidate_b", candidate_b.replace("\r\n", "\n"))]
    rng.shuffle(entries)
    option_1_label, option_1_text = entries[0]
    option_2_label, option_2_text = entries[1]
    rubric_lines = "\n".join(f"- {criterion}" for criterion in case.judge_rubric)
    prompt = (
        f"# Blind A/B Evaluation: {case.case_id} ({case.title})\n\n"
        f"## Task Prompt\n{case.prompt}\n\n"
        f"## Grading Rubric\n{rubric_lines}\n\n"
        f"## Option 1\n{option_1_text.strip()}\n\n"
        f"## Option 2\n{option_2_text.strip()}\n\n"
        "## Instructions\n"
        "Judge Option 1 and Option 2 solely against the Task Prompt and Grading Rubric. "
        "Return `Option 1`, `Option 2`, or `Tie` with concise evidence.\n"
    )
    return BlindABBundle(
        case_id=case.case_id,
        seed=seed,
        prompt=prompt,
        key={"Option 1": option_1_label, "Option 2": option_2_label},
    )


def resolve_blind_ab(bundle: BlindABBundle, winner_label: str) -> str:
    cleaned = winner_label.strip()
    if cleaned.lower() == "tie":
        return "tie"
    if cleaned not in bundle.key:
        raise ValueError(f"Unknown winner label {winner_label!r}; expected 'Option 1', 'Option 2', or 'Tie'.")
    return bundle.key[cleaned]


def build_eval_prompt(root: Path, case: EvalCase) -> str:
    """Builds a self-contained prompt combining the target skill instructions and eval task."""
    skill_path = root / ".agents" / "skills" / case.skill / "SKILL.md"
    skill_text = skill_path.read_text(encoding="utf-8").strip() if skill_path.is_file() else ""
    parts = [f"You are being evaluated on the Builder skill `{case.skill}`."]
    if skill_text:
        parts.append(f"Follow these skill instructions strictly:\n\n{skill_text}")
    parts.append(f"Task ({case.case_id}: {case.title}):\n{case.prompt}")
    if case.validator == "ordered_actions":
        parts.append("Respond with ONLY the space-separated action names on a single line. No markdown or explanation.")
    else:
        parts.append("Respond directly with the requested output only. Do not wrap the entire answer in commentary.")
    return "\n\n".join(parts) + "\n"


def split_runner_command(raw_command: str) -> list[str]:
    """Splits a runner command string into argv without stripping Windows path backslashes."""
    tokens = shlex.split(raw_command, posix=(os.name != "nt"))
    if os.name == "nt":
        return [token[1:-1] if len(token) >= 2 and token[0] == token[-1] and token[0] in {"'", '"'} else token
                for token in tokens]
    return tokens


def _skill_name_from_path(path_text: str) -> str | None:
    normalized = path_text.replace("\\", "/")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    parts = normalized.split("/")
    if len(parts) >= 3 and parts[0] == ".agents" and parts[1] == "skills":
        return parts[2]
    return None


def _run_git_bytes(root: Path, arguments: list[str]) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(
            ["git", "-C", str(root), *arguments],
            capture_output=True,
            timeout=30,
            check=False,
        )
    except (FileNotFoundError, OSError, subprocess.TimeoutExpired) as error:
        raise ValueError(f"git {' '.join(arguments)} failed: {error}") from error


def changed_skills_of(
    root: Path,
    base_ref: str | None = None,
    run_git: Callable[[Path, list[str]], subprocess.CompletedProcess[bytes]] | None = None,
) -> set[str]:
    """Returns registered skills modified in the working tree or since base_ref."""
    git_runner = run_git or _run_git_bytes
    changed_paths: list[str] = []

    status = git_runner(root, ["status", "--porcelain", "-z"])
    if status.returncode:
        detail = status.stderr.decode("utf-8", errors="replace").strip() or f"exit code {status.returncode}"
        raise ValueError(f"git status failed: {detail}")
    entries = status.stdout.split(b"\0")
    index = 0
    while index < len(entries):
        entry = entries[index]
        index += 1
        if len(entry) < 4:
            continue
        code = entry[:2].decode("ascii", errors="replace")
        changed_paths.append(entry[3:].decode("utf-8", errors="replace"))
        if ("R" in code or "C" in code) and index < len(entries):
            changed_paths.append(entries[index].decode("utf-8", errors="replace"))
            index += 1

    if base_ref is not None:
        if not base_ref.strip() or base_ref.startswith("-"):
            raise ValueError(f"Invalid base_ref {base_ref!r}.")
        diff = git_runner(root, ["diff", "--name-only", "-z", base_ref, "--"])
        if diff.returncode:
            detail = diff.stderr.decode("utf-8", errors="replace").strip() or f"exit code {diff.returncode}"
            raise ValueError(f"git diff {base_ref!r} failed: {detail}")
        for raw_path in diff.stdout.split(b"\0"):
            if raw_path:
                changed_paths.append(raw_path.decode("utf-8", errors="replace"))

    known = registered_skills_of(root)
    detected = {name for path in changed_paths if (name := _skill_name_from_path(path)) is not None}
    return detected & known


def _default_eval_runner(
    command: list[str], prompt: str, timeout_seconds: float, cwd: Path
) -> subprocess.CompletedProcess[str]:
    resolved = shutil.which(command[0])
    argv = [resolved or command[0], *command[1:]]
    return subprocess.run(
        argv,
        input=prompt,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_seconds,
        cwd=cwd,
        check=False,
    )


def run_eval_suite(
    root: Path,
    cases: list[EvalCase],
    command: list[str],
    *,
    timeout_seconds: float = 120.0,
    run_command: Callable[[list[str], str, float, Path], subprocess.CompletedProcess[str]] | None = None,
) -> tuple[dict[str, str], dict[str, str]]:
    """Executes each eval case through an explicit argv runner and returns (responses, errors)."""
    if not command or not command[0].strip():
        raise ValueError("Runner command must be a non-empty argv list.")
    if not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be a finite positive number.")
    executor = run_command or _default_eval_runner
    responses: dict[str, str] = {}
    errors: dict[str, str] = {}
    for case in cases:
        prompt = build_eval_prompt(root, case)
        try:
            completed = executor(command, prompt, timeout_seconds, root)
        except subprocess.TimeoutExpired:
            errors[case.case_id] = f"runner timed out after {timeout_seconds}s"
            continue
        except (FileNotFoundError, OSError) as error:
            errors[case.case_id] = f"runner execution failed: {error}"
            continue
        if completed.returncode:
            detail = (completed.stderr or completed.stdout or "").strip() or f"exit code {completed.returncode}"
            errors[case.case_id] = f"runner exited {completed.returncode}: {detail}"
            continue
        responses[case.case_id] = (completed.stdout or "").strip()
    return responses, errors
