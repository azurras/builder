"""Replay reviewed local scenarios and produce record_run evidence."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, replace
import json
from pathlib import Path
import random
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "write-test-report/scripts"))
from record_run import append_case, candidate_commit_of, parse_criteria, record_command

KINDS = {"happy", "negative", "boundary", "regression"}


@dataclass(frozen=True)
class Scenario:
    feature: str
    name: str
    kind: str
    arguments: tuple[str, ...]
    expected_exit: int
    expected_text: str


def unique_fields(pairs):
    fields = {}
    for name, value in pairs:
        if name in fields:
            raise ValueError(f"duplicate field {name!r}")
        fields[name] = value
    return fields


def valid_label(label: object) -> bool:
    return isinstance(label, str) and bool(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9 ._-]{0,79}", label))


def parse_scenario(feature: str, fields: object) -> Scenario:
    if not isinstance(fields, dict) or fields.keys() != {"name", "kind", "args", "exit", "contains"}:
        raise ValueError(f"{feature} requires name, kind, args, exit and contains")
    name, kind, arguments = fields["name"], fields["kind"], fields["args"]
    if not valid_label(name) or not isinstance(kind, str) or kind not in KINDS:
        raise ValueError(f"{feature} needs a short case name and a kind from {sorted(KINDS)}")
    if not isinstance(arguments, list) or any(not isinstance(arg, str) or "\0" in arg for arg in arguments):
        raise ValueError(f"{feature}/{name} needs an argument list of strings without NUL")
    expected_exit, expected_text = fields["exit"], fields["contains"]
    if type(expected_exit) is not int or not 0 <= expected_exit <= 255:
        raise ValueError(f"{feature}/{name} needs an exit code from 0 to 255")
    if not isinstance(expected_text, str) or not expected_text.strip() or not expected_text.isprintable():
        raise ValueError(f"{feature}/{name} needs a nonblank single-line output fragment")
    return Scenario(feature, name, kind, tuple(arguments), expected_exit, expected_text)


def load_features(path: Path) -> list[Scenario]:
    features = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    if not isinstance(features, dict) or not features:
        raise ValueError("supply a nonempty feature object")
    scenarios = []
    for feature, entries in features.items():
        if not valid_label(feature) or not isinstance(entries, list) or not entries:
            raise ValueError("each named feature needs a nonempty case list")
        cases = [parse_scenario(feature, entry) for entry in entries]
        if len({case.name for case in cases}) != len(cases):
            raise ValueError(f"{feature} has duplicate case names")
        scenarios.extend(cases)
    return scenarios


def clean_revision(checkout: Path) -> str:
    revision = candidate_commit_of(checkout)
    if not revision:
        raise ValueError("use a committed Git checkout")
    status = subprocess.run(["git", "status", "--porcelain"], cwd=checkout, capture_output=True,
                            timeout=30, check=True)
    if status.stdout:
        raise ValueError("checkout contains changes. Commit the candidate and keep evidence outside it")
    return revision


def exercise(cases: list[Scenario], driver: list[str], checkout: Path, evidence: Path,
             seed: int, criteria: tuple[str, ...]) -> int:
    revision = clean_revision(checkout)
    order = random.Random(seed).sample(cases, len(cases))
    evidence.touch(exist_ok=False)
    passed = 0
    elapsed_ms = 0
    for case in order:
        label = f"{case.feature} / {case.name} ({case.kind}, seed {seed})"
        observation = record_command(label, [*driver, *case.arguments], checkout, case.expected_exit,
                                     60, criteria, expected_output=case.expected_text)
        try:
            stable = observation.candidate_commit == revision and clean_revision(checkout) == revision
        except (ValueError, OSError, subprocess.SubprocessError):
            append_case(evidence, replace(observation, passed=False))
            raise
        verified = replace(observation, passed=observation.passed and stable)
        append_case(evidence, verified)
        elapsed_ms += verified.elapsed_ms
        passed += int(verified.passed)
        print(f"[{'pass' if verified.passed else 'FAIL'}] {label}")
        if not stable:
            raise ValueError("candidate changed during replay. Rebuild and rerun with fresh evidence")
    counts = dict(Counter(case.kind for case in cases))
    print(json.dumps(dict(candidate=revision, seed=seed, passed=passed, failed=len(cases) - passed,
                          elapsed_ms=elapsed_ms, cases_by_kind=counts), sort_keys=True))
    return 0 if passed == len(cases) else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    listing = modes.add_parser("list")
    run = modes.add_parser("run")
    for mode in (listing, run):
        mode.add_argument("--map", type=Path, required=True)
        mode.add_argument("--feature")
    run.add_argument("--checkout", type=Path, required=True)
    run.add_argument("--evidence", type=Path, required=True)
    run.add_argument("--seed", type=int, default=0)
    run.add_argument("--ac", action="append", default=[])
    run.add_argument("driver", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    try:
        scenarios = load_features(args.map)
        selected = [case for case in scenarios if args.feature in (None, case.feature)]
        if not selected:
            raise ValueError("unknown feature. Use list to see supported features")
        if args.mode == "list":
            for case in selected:
                print(f"{case.feature} / {case.name} ({case.kind})")
            return 0
        if args.driver[:1] != ["--"] or len(args.driver) < 2:
            raise ValueError("supply a reviewed local driver after --")
        return exercise(selected, args.driver[1:], args.checkout.resolve(), args.evidence.resolve(),
                        args.seed, parse_criteria(args.ac))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f"cannot replay: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
