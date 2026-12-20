import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from change_spec import spec_metadata, validate_spec

NEW_SPEC = ROOT / ".agents/skills/write-implementation-plan/scripts/new_spec.py"
CHECK_ALL = ROOT / ".agents/check_all.py"


class NewSpecAndCheckAllTests(unittest.TestCase):
    def test_new_spec_scaffolds_valid_builder_and_spoke_drafts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "spokes.json").write_text(
                json.dumps({
                    "spokes": [{
                        "slug": "site-dev",
                        "name": "site.dev",
                        "repository": "https://github.com/example/site.dev.git",
                        "defaultBranch": "main",
                        "description": "Site spoke.",
                    }],
                    "projects": [{
                        "slug": "local-cleanup",
                        "name": "Local Cleanup",
                        "status": "active",
                        "description": "No repo.",
                    }],
                }),
                encoding="utf-8",
            )

            builder_run = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--project", "builder",
                    "--title", "Add starter helper",
                    "--mode", "native",
                    "--reason", "CLI helper only.",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, builder_run.returncode, builder_run.stderr)
            builder_spec = Path(builder_run.stdout.strip())
            self.assertTrue(builder_spec.is_file())
            self.assertIn("-builder-add-starter-helper.md", builder_spec.name)
            text = builder_spec.read_text(encoding="utf-8")
            self.assertEqual([], validate_spec(text, builder_spec))
            self.assertEqual("builder", spec_metadata(text, builder_spec)["Project"])
            self.assertIn("https://github.com/azurras/builder.git", text)

            spoke_run = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--project", "site-dev",
                    "--title", "Add health route",
                    "--mode", "runtime",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, spoke_run.returncode, spoke_run.stderr)
            spoke_spec = Path(spoke_run.stdout.strip())
            spoke_text = spoke_spec.read_text(encoding="utf-8")
            self.assertEqual([], validate_spec(spoke_text, spoke_spec))
            self.assertIn("https://github.com/example/site.dev.git", spoke_text)
            self.assertEqual("runtime", spec_metadata(spoke_text, spoke_spec)["Proof Mode"])

            missing_reason = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--project", "builder",
                    "--title", "No reason",
                    "--mode", "native",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, missing_reason.returncode)

            bad_project = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--project", "unknown-slug",
                    "--title", "Bad project",
                    "--mode", "runtime",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, bad_project.returncode)

    def test_check_all_fails_incomplete_transcript_even_when_controls_pass(self):
        with tempfile.TemporaryDirectory() as folder:
            responses = Path(folder) / "responses.json"
            responses.write_text('{"EVAL-03":"publish_and_confirm"}', encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", str(CHECK_ALL), "--root", str(ROOT), "--skip-tests",
                 "--responses", str(responses)], capture_output=True, text=True, check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("[pass] grader controls", result.stdout)
        self.assertIn("[FAIL] response grading", result.stdout)
        self.assertIn("missing response for case", result.stdout)

    def test_check_all_reports_pass_and_failure_without_recursion(self):
        with tempfile.TemporaryDirectory() as folder:
            bad_root = Path(folder).resolve()
            (bad_root / "spokes.json").write_text('{"spokes": [], "projects": []}\n', encoding="utf-8")
            fail_run = subprocess.run(
                [sys.executable, "-B", str(CHECK_ALL), "--root", str(bad_root), "--skip-tests"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(1, fail_run.returncode)
            self.assertIn("[FAIL]", fail_run.stdout)

        ok_run = subprocess.run(
            [sys.executable, "-B", str(CHECK_ALL), "--root", str(ROOT), "--seed", "42", "test_change_spec"],
            capture_output=True, text=True, check=False,
        )
        self.assertIn("[pass] grader controls", ok_run.stdout)
        self.assertIn("Response grading not run", ok_run.stdout)
        self.assertIn("[pass] eval catalog", ok_run.stdout)
        self.assertIn("[pass] unit tests", ok_run.stdout)


if __name__ == "__main__":
    unittest.main()
