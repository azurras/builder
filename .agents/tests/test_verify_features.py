from pathlib import Path
import sys
import itertools
import json
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/skills/write-verification-report/scripts"))
import record_run

RUNNER = ROOT / ".agents/skills/verify-local-app/scripts/verify_features.py"


def report_for(observations):
    cases = [
        record_run.RecordedCase("probe", "command", "now", 1, "probe", "observed", passed,
                                "exit 0", ".", revision)
        for revision, passed in observations
    ]
    return record_run.render_report(cases, title="probe", story="candidate identity", branch="main",
                                    project="builder", environment=[], cleanup="No persistent state.")


class CompletionTests(unittest.TestCase):
    def test_only_one_known_passing_revision_can_complete(self):
        states = tuple(itertools.product(("abc1234", "def4567", None, "unknown"), (True, False)))
        for length in range(1, 4):
            for trace in itertools.product(states, repeat=length):
                first = trace[0][0]
                can_finish = first in ("abc1234", "def4567") and all(step == (first, True) for step in trace)
                status = "complete" if can_finish else "draft"
                self.assertIn("## Document Status\n" + status, report_for(trace), trace)

    def test_full_revisions_with_the_same_prefix_are_distinct(self):
        self.assertIn("## Document Status\ndraft", report_for([("a"*40, True), ("a"*39+"b", True)]))

class FeatureReplayTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        self.checkout = self.folder / "checkout"
        self.checkout.mkdir()
        self.feature_map = self.folder / "map.json"
        self.evidence = self.folder / "cases.jsonl"
        self.driver = self.checkout / "driver.py"
        self.driver.write_text("import sys\nprint(sys.argv[1])\n", encoding="utf-8")
        for arguments in (["init", "-q"], ["add", "driver.py"],
                          ["-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
                           "commit", "-qm", "Create local CLI"]):
            subprocess.run(["git", *arguments], cwd=self.checkout, check=True, capture_output=True)
        self.cases = [{"name": kind, "kind": kind, "args": [kind], "exit": 0, "contains": kind}
                      for kind in ("happy", "negative", "boundary")]
        self.write_map()

    def write_map(self):
        self.feature_map.write_text(json.dumps({"preview": self.cases}), encoding="utf-8")

    def replay(self, *extra, evidence=None, driver=None):
        return subprocess.run([sys.executable, str(RUNNER), "run", "--map", str(self.feature_map),
                               "--seed", "15", "--checkout", str(self.checkout), "--ac", "AC-2",
                               "--evidence", str(evidence or self.evidence), *extra, "--", sys.executable,
                               *(driver or ["driver.py"])], text=True, capture_output=True, timeout=30)

    def test_replay_preserves_order_tags_and_results_without_overwriting(self):
        first = self.replay("--feature", "preview")
        second = self.replay(evidence=self.folder / "second.jsonl")
        self.assertEqual((0, 0), (first.returncode, second.returncode), first.stderr + second.stderr)
        self.assertEqual(first.stdout.splitlines()[:-1], second.stdout.splitlines()[:-1])
        summary = json.loads(first.stdout.splitlines()[-1])
        self.assertEqual({"happy": 1, "negative": 1, "boundary": 1}, summary["cases_by_kind"])
        self.assertEqual(3, summary["passed"])
        self.assertEqual(2, self.replay().returncode)
        cases = record_run.read_cases(self.evidence)
        self.assertEqual(3, len(cases))
        for case in cases:
            self.assertEqual(("AC-2",), case.criteria)
            self.assertEqual(summary["candidate"], case.candidate_commit)

    def test_bad_last_case_prevents_first_case_from_running(self):
        for field, invalid in (("args", "shell"), ("exit", True), ("contains", " "), ("kind", []),
                               ("name", "happy")):
            with self.subTest(field=field):
                self.cases[-1][field] = invalid
                self.write_map()
                self.assertEqual(2, self.replay().returncode)
                self.assertFalse(self.evidence.exists())
                self.cases[-1] = dict(name="boundary", kind="boundary", args=["boundary"],
                                      exit=0, contains="boundary")

    def test_output_must_come_from_the_driver(self):
        self.cases[0]["contains"] = "exit code: 0"
        self.write_map()
        replay = self.replay()
        self.assertEqual(1, replay.returncode, replay.stderr)
        self.assertEqual(1, json.loads(replay.stdout.splitlines()[-1])["failed"])
        failures = [case for case in record_run.read_cases(self.evidence) if not case.passed]
        self.assertEqual(1, len(failures))
        self.assertIn("happy", failures[0].case)

    def test_driver_change_stops_replay_and_keeps_failure(self):
        replay = self.replay(driver=["-c", "open('change', 'w').close()"])
        self.assertEqual(2, replay.returncode)
        self.assertIn("checkout contains changes", replay.stderr)
        self.assertEqual([False], [case.passed for case in record_run.read_cases(self.evidence)])
        self.assertEqual(2, self.replay(evidence=self.folder / "other.jsonl").returncode)
        self.assertFalse((self.folder / "other.jsonl").exists())

    def test_map_and_review_routes_are_discoverable(self):
        listing = subprocess.run([sys.executable, str(RUNNER), "list", "--map",
                                  str(RUNNER.parents[1] / "references/builder.json")],
                                 capture_output=True, text=True, check=True)
        self.assertIn("spoke-discovery", listing.stdout)
        for relative in ("deliver-change/SKILL.md", "deliver-change/references/coordination.md",
                         "verify-local-app/SKILL.md"):
            guidance = (ROOT / ".agents/skills" / relative).read_text(encoding="utf-8")
            self.assertIn("counterexample", guidance)
            self.assertIn("feature map", guidance)

    def test_builder_map_detects_drift_in_the_actual_spoke_cli(self):
        self.feature_map = RUNNER.parents[1] / "references/builder.json"
        driver = ROOT / ".agents/skills/deliver-change/scripts/manage_spoke_repositories.py"
        replay = self.replay(driver=[str(driver), "--root", str(ROOT)])
        self.assertEqual(0, replay.returncode, replay.stdout + replay.stderr)
        self.assertEqual(3, json.loads(replay.stdout.splitlines()[-1])["passed"])
