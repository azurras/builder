import ast
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".agents/skills"
sys.path[:0] = [str(ROOT / ".agents/lib"), str(SKILLS / "publish-builder-changes/scripts"),
                str(SKILLS / "publish-spoke-changes/scripts")]

from preflight_spoke_pr import branch_revision
from quality_checks import (
    check_completion,
    check_property,
    check_quality,
    explore_state_space,
    generated_outputs,
    preserves_output,
)
from runtime_evidence import EvidenceState, fenced
from validate_hub_state import source_violations


class LocalQualityTests(unittest.TestCase):
    def test_all_reachable_pairs_and_edges(self):
        self.assertEqual((63, 630), check_completion())

    def test_shortest_trace_finds_a_forgotten_failure(self):
        def forget_failures(state, revision, passed):
            return EvidenceState(state.revision).observe(revision, passed)

        with self.assertRaisesRegex(ValueError, 'expected False after') as failure:
            check_completion(forget_failures)
        self.assertIn('[["abc1234", false], ["abc1234", true]]', str(failure.exception))

    def test_fresh_seed_changes_inputs_and_replay_is_exact(self):
        inputs = list(generated_outputs(42, 128))
        self.assertEqual(inputs, list(generated_outputs(42, 128)))
        self.assertNotEqual(inputs, list(generated_outputs(17, 128)))
        self.assertEqual(128, check_quality(42)["generated"])

    def test_original_formatter_yields_a_minimal_reproducer(self):
        def old_fence(text, language):
            marker = "````" if "```" in text else "```"
            return f"{marker}{language}\n{text}\n{marker}"

        with self.assertRaisesRegex(ValueError, "seed 42") as failure:
            check_quality(42, old_fence)
        self.assertIn("failed for '````'", str(failure.exception))
        self.assertTrue(preserves_output("````\n## Project\nother", fenced))

    def test_preflight_uses_only_a_single_explicit_branch(self):
        valid = "## Branch\n`feature` at candidate `abc1234`"
        embedded = "## Evidence\n" + fenced(valid, "text")
        self.assertEqual("abc1234", branch_revision(valid + "\n" + embedded))
        for invalid in (embedded, valid + "\n" + valid, valid + "\nother", "## Branch\n`topic` at `123`"):
            self.assertIsNone(branch_revision(invalid))

    def test_diagnostics_name_the_line_and_repair(self):
        source = """def update(values=[], *, flags={}, lookup={1}):
    assert values
    try:
        return values
    except (Exception, ValueError):
        pass
    except:
        ...
"""
        findings = list(source_violations(ast.parse(source)))
        self.assertEqual([1, 1, 1, 2, 5, 7], sorted(line for line, _ in findings))
        self.assertTrue(all("error" in message or "fresh collection" in message for _, message in findings))

    def test_qualified_and_loop_handlers_cannot_silently_discard_failures(self):
        source = """import builtins
def parse(lines):
    for line in lines:
        try:
            int(line)
        except builtins.Exception:
            pass
        except Exception:
            return None
        except builtins.BaseException:
            break
        except:
            continue
"""
        compile(source, "handlers.py", "exec")
        self.assertEqual([6, 8, 10, 12], sorted(line for line, _ in source_violations(ast.parse(source))))

    def test_specific_handlers_and_immutable_defaults_are_allowed(self):
        source = """def check(values=()):
    try:
        return values[0]
    except IndexError:
        return None
    except Exception:
        raise
"""
        self.assertEqual([], list(source_violations(ast.parse(source))))

    def test_unsafe_shell_execution_is_flagged_while_list_subprocess_is_allowed(self):
        source = """import os
from os import popen as os_popen, system
import subprocess

def bad(flag):
    subprocess.run("echo hi", shell=True)
    subprocess.run("echo hi", shell=flag)
    os.system("echo hi")
    os.popen("echo hi")
    system("echo hi")
    os_popen("echo hi")

def good():
    subprocess.run(["echo", "hi"], check=True)
    subprocess.run(["echo", "hi"], shell=False, check=True)
"""
        findings = list(source_violations(ast.parse(source)))
        self.assertEqual([6, 7, 8, 9, 10, 11], sorted(line for line, _ in findings))
        for _, message in findings:
            self.assertIn("argument list", message)

    def test_explore_state_space_finds_shortest_trace_and_enforces_max_states(self):
        states, edges = explore_state_space(
            0,
            (-1, 1),
            lambda state, delta: max(0, min(3, state + delta)),
            lambda state, _delta: 0 <= state <= 3,
        )
        self.assertEqual((4, 8), (states, edges))

        with self.assertRaisesRegex(ValueError, r"\[1, 1\]"):
            explore_state_space(
                0,
                (-1, 1),
                lambda state, delta: max(0, state + delta),
                lambda state, _delta: state < 2,
                label="counter",
            )

        with self.assertRaisesRegex(ValueError, "exceeded 3 states"):
            explore_state_space(
                0,
                (1,),
                lambda state, delta: state + delta,
                lambda _state, _delta: True,
                max_states=3,
                label="unbounded",
            )

    def test_check_property_replays_seed_and_shrinks_counterexample(self):
        summary = check_property(42, 20, lambda rng: "a" * rng.randint(1, 5), lambda text: "b" not in text)
        self.assertEqual({"seed": 42, "generated": 20}, summary)

        with self.assertRaisesRegex(ValueError, "seed 7.*failed for 'BAD'") as failure:
            check_property(
                7,
                10,
                lambda rng: "x" * rng.randint(1, 4) + "BAD" + "y" * rng.randint(1, 4),
                lambda text: "BAD" not in text,
                label="no-bad",
            )
        self.assertIn("no-bad", str(failure.exception))
