"""Offline checks for the evidence produced during Builder delivery."""
from __future__ import annotations

from collections import deque
from itertools import product
import json
import random
from collections.abc import Callable, Iterator

from artifact_quality import fenced_blocks, markdown_sections
from runtime_evidence import EvidenceState, fenced

VALID_IDS = ("abc1234", "a" * 40, "a" * 39 + "b")
OBSERVATIONS = tuple(product((*VALID_IDS, None, "invalid"), (True, False)))
Transition = Callable[[EvidenceState, str | None, bool], EvidenceState]


def check_completion(transition: Transition = EvidenceState.observe) -> tuple[int, int]:
    """Breadth-first search on implementation x reference, including cycles."""
    initial = (EvidenceState(), frozenset(), False)
    queue = deque([(initial, ())])
    visited = {initial}
    edges = 0
    while queue:
        (state, revisions, failed), trace = queue.popleft()
        for revision, passed in OBSERVATIONS:
            edges += 1
            actual = transition(state, revision, passed)
            seen = revisions.union([revision])
            any_failure = failed or not passed
            expected = not any_failure and len(seen) == 1 and seen.issubset(VALID_IDS)
            path = (*trace, (revision, passed))
            if actual.complete != expected:
                raise ValueError(f"completion expected {expected} after {json.dumps(path)}")
            pair = (actual, seen, any_failure)
            if pair not in visited:
                if len(visited) >= 4096:
                    raise ValueError("completion model exceeded 4096 states. Check the state abstraction")
                visited.add(pair)
                queue.append((pair, path))
    return len(visited), edges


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


def check_quality(seed: int, formatter: Callable[[str, str], str] = fenced) -> dict[str, int]:
    states, transitions = check_completion()
    total = 128
    for index, text in enumerate(generated_outputs(seed, total), 1):
        if not preserves_output(text, formatter):
            minimal = minimize_failure(text, lambda sample: not preserves_output(sample, formatter))
            raise ValueError(f"seed {seed}, example {index}: evidence fence failed for {minimal!r}")
    return dict(seed=seed, states=states, transitions=transitions, generated=total)
