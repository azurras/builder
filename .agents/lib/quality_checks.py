"""Offline state-space and seeded property checks for Builder delivery."""
from __future__ import annotations

from collections import deque
from collections.abc import Callable, Iterable, Iterator
from itertools import product
import json
import random
from typing import TypeVar

from artifact_quality import fenced_blocks, markdown_sections
from runtime_evidence import EvidenceState, fenced

S = TypeVar("S")
A = TypeVar("A")
T = TypeVar("T")

VALID_IDS = ("abc1234", "a" * 40, "a" * 39 + "b")
OBSERVATIONS = tuple(product((*VALID_IDS, None, "invalid"), (True, False)))
Transition = Callable[[EvidenceState, str | None, bool], EvidenceState]


def explore_state_space(
    initial_state: S,
    inputs: Iterable[A],
    step: Callable[[S, A], S],
    invariant: Callable[[S, A], bool],
    *,
    max_states: int = 4096,
    label: str = "state model",
    failure_message: Callable[[S, tuple[A, ...]], str] | None = None,
) -> tuple[int, int]:
    """Breadth-first search over reachable states; raises ValueError with a shortest failing trace."""
    alphabet = tuple(inputs)
    queue: deque[tuple[S, tuple[A, ...]]] = deque([(initial_state, ())])
    visited: set[S] = {initial_state}
    edges = 0
    while queue:
        state, trace = queue.popleft()
        for action in alphabet:
            edges += 1
            next_state = step(state, action)
            path = (*trace, action)
            if not invariant(next_state, action):
                if failure_message is not None:
                    raise ValueError(failure_message(next_state, path))
                raise ValueError(f"{label} invariant failed after {json.dumps(path, default=str)}")
            if next_state not in visited:
                if len(visited) >= max_states:
                    raise ValueError(f"{label} exceeded {max_states} states. Check the state abstraction")
                visited.add(next_state)
                queue.append((next_state, path))
    return len(visited), edges


def check_completion(transition: Transition = EvidenceState.observe) -> tuple[int, int]:
    """Breadth-first search on implementation x reference, including cycles."""
    initial = (EvidenceState(), frozenset(), False)

    def step(pair: tuple[EvidenceState, frozenset[str | None], bool], action: tuple[str | None, bool]):
        state, revisions, failed = pair
        revision, passed = action
        return (
            transition(state, revision, passed),
            revisions.union([revision]),
            failed or not passed,
        )

    def matches_reference(pair: tuple[EvidenceState, frozenset[str | None], bool], _action: tuple[str | None, bool]) -> bool:
        actual, seen, any_failure = pair
        expected = not any_failure and len(seen) == 1 and seen.issubset(VALID_IDS)
        return actual.complete == expected

    def format_failure(pair: tuple[EvidenceState, frozenset[str | None], bool], trace: tuple[tuple[str | None, bool], ...]) -> str:
        _, seen, any_failure = pair
        expected = not any_failure and len(seen) == 1 and seen.issubset(VALID_IDS)
        return f"completion expected {expected} after {json.dumps(trace)}"

    return explore_state_space(
        initial,
        OBSERVATIONS,
        step,
        matches_reference,
        max_states=4096,
        label="completion model",
        failure_message=format_failure,
    )


def generated_outputs(seed: int, count: int) -> Iterator[str]:
    choices = random.Random(seed)
    for _ in range(count):
        delimiter = choices.choice(("`", "~")) * choices.randint(3, 48)
        heading = choices.choice(("Branch", "Document Status", "Project", "Evidence"))
        prefix = choices.choice(("", "   ", "\t"))
        padding = "line\n" * choices.choice((0, 1, 29, 31))
        newline = choices.choice(("\n", "\r\n"))
        yield padding + newline.join((prefix + delimiter, "## " + heading, "complete", delimiter))


def preserves_output(text: str, formatter: Callable[[str, str], str]) -> bool:
    block = formatter(text, "text")
    boundaries = list(fenced_blocks(block))
    if len(boundaries) != 1:
        return False
    opening, closing = boundaries[0]
    if not closing or block[opening.end():closing.start()] != "\n" + text + "\n":
        return False
    report = f"## Evidence\n{block}\n## Project\nbuilder"
    return markdown_sections(report) == {"Evidence": block, "Project": "builder"}


def minimize_failure(text: str, fails: Callable[[str], bool]) -> str:
    """Remove chunks while preserving the failure, down to single characters."""
    width = max(1, len(text) // 2)
    while width:
        position = 0
        while position + width <= len(text):
            shorter = text[:position] + text[position + width:]
            if fails(shorter):
                text = shorter
            else:
                position += 1
        width //= 2
    return text


def check_property(
    seed: int,
    count: int,
    generator: Callable[[random.Random], T],
    holds: Callable[[T], bool],
    *,
    shrink: Callable[[T, Callable[[T], bool]], T] | None = None,
    label: str = "property",
) -> dict[str, int]:
    """Run a seeded property check and report a minimized counterexample on failure."""
    rng = random.Random(seed)
    for index in range(1, count + 1):
        sample = generator(rng)
        if not holds(sample):
            if shrink is not None:
                minimal = shrink(sample, lambda item: not holds(item))
            elif isinstance(sample, str):
                minimal = minimize_failure(sample, lambda item: not holds(item))
            else:
                minimal = sample
            raise ValueError(f"seed {seed}, example {index}: {label} failed for {minimal!r}")
    return {"seed": seed, "generated": count}


def check_quality(seed: int, formatter: Callable[[str, str], str] = fenced) -> dict[str, int]:
    states, transitions = check_completion()
    total = 128
    samples = iter(generated_outputs(seed, total))
    summary = check_property(
        seed,
        total,
        lambda _rng: next(samples),
        lambda text: preserves_output(text, formatter),
        label="evidence fence",
    )
    return dict(seed=summary["seed"], states=states, transitions=transitions, generated=summary["generated"])
