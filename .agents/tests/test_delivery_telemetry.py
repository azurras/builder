import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from delivery_telemetry import collect_telemetry, render_telemetry_markdown
from spec_fixture import reviewed_spec

TELEMETRY_CLI = ROOT / ".agents/skills/chief-of-staff/scripts/report_delivery_telemetry.py"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


class DeliveryTelemetryTests(unittest.TestCase):
    def test_collect_telemetry_measures_specs_evals_and_git_reverts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            for args in (
                ("init", "-b", "main"),
                ("config", "user.name", "Fixture"),
                ("config", "user.email", "fixture@example.invalid"),
                ("config", "commit.gpgsign", "false"),
            ):
                git(root, *args)

            (root / "a.txt").write_text("1\n", encoding="utf-8")
            git(root, "add", "a.txt")
            git(root, "commit", "-m", "Revert detection in telemetry")
            (root / "a.txt").write_text("0\n", encoding="utf-8")
            git(root, "add", "a.txt")
            git(root, "commit", "-m", 'Revert "Revert detection in telemetry"')

            specs = root / "docs/specs"
            specs.mkdir(parents=True)
            complete_spec = reviewed_spec("a" * 40, project="builder", mode="native | Docs only.", count=2)
            draft_spec = (
                reviewed_spec("b" * 40, project="site-dev", mode="runtime", count=1)
                .replace("- **Status:** `verified`", "- **Status:** `draft`")
            )
            (specs / "2026-12-20-10-00-builder-one.md").write_text(complete_spec, encoding="utf-8")
            (specs / "2026-12-20-10-01-site-dev-two.md").write_text(draft_spec, encoding="utf-8")
            (specs / "index.md").write_text("# Index\n", encoding="utf-8")

            metrics = collect_telemetry(root)
            self.assertEqual(2, metrics["total_specs"])
            self.assertEqual(1, metrics["completed_specs"])
            self.assertEqual(0.5, metrics["completion_rate"])
            self.assertEqual(3, metrics["total_acceptance_criteria"])
            self.assertEqual({"native": 1, "runtime": 1}, metrics["by_proof_mode"])
            self.assertEqual(2, metrics["git_commits_total"])
            self.assertEqual(1, metrics["git_revert_commits"])
            self.assertEqual(0.5, metrics["revert_rate"])

            rendered = render_telemetry_markdown(metrics)
            self.assertIn("# Builder Delivery Telemetry", rendered)
            self.assertIn("50.0%", rendered)
            self.assertIn("1 reverts", rendered)

    def test_non_git_directory_and_cli_are_read_only(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "docs/specs").mkdir(parents=True)
            before = {
                path.relative_to(root): (path.read_bytes(), path.stat().st_mtime_ns)
                for path in root.rglob("*")
                if path.is_file()
            }
            json_run = subprocess.run(
                [sys.executable, "-B", str(TELEMETRY_CLI), "--root", str(root), "--json"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, json_run.returncode, json_run.stderr)
            payload = json.loads(json_run.stdout)
            self.assertEqual(0, payload["git_commits_total"])
            self.assertEqual(0.0, payload["revert_rate"])

            md_run = subprocess.run(
                [sys.executable, "-B", str(TELEMETRY_CLI), "--root", str(root)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, md_run.returncode, md_run.stderr)
            self.assertIn("# Builder Delivery Telemetry", md_run.stdout)

            after = {
                path.relative_to(root): (path.read_bytes(), path.stat().st_mtime_ns)
                for path in root.rglob("*")
                if path.is_file()
            }
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
