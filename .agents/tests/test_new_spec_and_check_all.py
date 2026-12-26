import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from change_spec import spec_metadata, validate_spec
from hub_locks import acquire_file_lock, hub_publish_lock_path, staging_directory_of

NEW_SPEC = ROOT / ".agents/skills/write-change-spec/scripts/new_spec.py"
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

    def test_check_all_validates_changed_skills_only_and_forwards_run_evals(self):
        bad_combo = subprocess.run(
            [sys.executable, "-B", str(CHECK_ALL), "--root", str(ROOT), "--skip-tests", "--changed-skills-only"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(2, bad_combo.returncode)
        self.assertIn("--changed-skills-only requires --run-evals", bad_combo.stderr)

        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder).resolve()
            (repo / ".agents/skills/demo/SKILL.md").parent.mkdir(parents=True)
            (repo / ".agents/skills/demo/SKILL.md").write_text("---\nname: demo\ndescription: Demo.\n---\n", encoding="utf-8")
            (repo / ".agents/evals/cases.json").parent.mkdir(parents=True)
            (repo / ".agents/evals/cases.json").write_text(
                json.dumps({"version": 2, "cases": [{
                    "id": "EVAL-01", "skill": "demo", "title": "Demo", "prompt": "Say ok.",
                    "must_match": ["ok"], "must_not_match": [], "judge_rubric": ["Contains ok."],
                }]}),
                encoding="utf-8",
            )
            for args in (
                ["init"],
                ["config", "user.email", "test@example.com"],
                ["config", "user.name", "Test"],
                ["add", "."],
                ["commit", "-m", "init"],
            ):
                subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
            forwarded = subprocess.run(
                [sys.executable, "-B", str(CHECK_ALL), "--root", str(repo), "--skip-tests",
                 "--run-evals", "claude", "--changed-skills-only"],
                capture_output=True, text=True, check=False,
            )
            self.assertIn("[pass] live skill evals", forwarded.stdout)
            self.assertIn("No changed skills to evaluate.", forwarded.stdout)

    def test_new_spec_staged_and_promote_lifecycle(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / ".git").mkdir()
            (root / "spokes.json").write_text(
                json.dumps({
                    "spokes": [{
                        "slug": "site-dev",
                        "name": "site.dev",
                        "repository": "https://github.com/example/site.dev.git",
                        "defaultBranch": "main",
                        "description": "Site spoke.",
                    }],
                    "projects": [],
                }),
                encoding="utf-8",
            )

            staged_run = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--project", "site-dev",
                    "--title", "Staged health route",
                    "--mode", "runtime",
                    "--staged",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, staged_run.returncode, staged_run.stderr)
            staged_path = Path(staged_run.stdout.strip())
            self.assertEqual(staging_directory_of(root), staged_path.parent)
            self.assertTrue(staged_path.is_file())
            self.assertFalse((root / "docs" / "specs").exists())
            staged_text = staged_path.read_text(encoding="utf-8")
            self.assertEqual([], validate_spec(staged_text, root / "docs" / "specs" / staged_path.name))

            lock_path = hub_publish_lock_path(root)
            with acquire_file_lock(lock_path, owner="busy-publisher", timeout_seconds=0.0):
                locked_promote = subprocess.run(
                    [
                        sys.executable, "-B", str(NEW_SPEC),
                        "--root", str(root),
                        "--promote", str(staged_path),
                    ],
                    capture_output=True, text=True, check=False,
                )
            self.assertEqual(1, locked_promote.returncode)
            self.assertIn("busy-publisher", locked_promote.stderr)
            self.assertTrue(staged_path.is_file())
            self.assertFalse((root / "docs" / "specs" / staged_path.name).exists())

            promote_run = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--promote", str(staged_path),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, promote_run.returncode, promote_run.stderr)
            promoted_path = Path(promote_run.stdout.strip())
            self.assertEqual(root / "docs" / "specs" / staged_path.name, promoted_path)
            self.assertTrue(promoted_path.is_file())
            self.assertFalse(staged_path.exists())
            self.assertFalse(lock_path.exists())

            staged_path.write_text(staged_text, encoding="utf-8")
            overwrite_promote = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--promote", str(staged_path),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(1, overwrite_promote.returncode)
            self.assertIn("Refusing to overwrite", overwrite_promote.stderr)
            self.assertTrue(staged_path.is_file())
            self.assertTrue(promoted_path.is_file())

    def test_new_spec_staged_refuses_non_git_root_without_creating_git_dir(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "spokes.json").write_text('{"spokes": [], "projects": []}\n', encoding="utf-8")
            run = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--project", "builder",
                    "--title", "No git root",
                    "--mode", "native",
                    "--reason", "CLI helper only.",
                    "--staged",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(1, run.returncode)
            self.assertIn(".git", run.stderr)
            self.assertFalse((root / ".git").exists())

    def test_new_spec_argument_validation_and_mutual_exclusion(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / ".git").mkdir()
            (root / "spokes.json").write_text('{"spokes": [], "projects": []}\n', encoding="utf-8")
            dummy = root / ".git" / "builder-staging" / "2026-12-26-11-36-builder-demo.md"

            missing_project = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--title", "Missing project",
                    "--mode", "runtime",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, missing_project.returncode)
            self.assertIn("--project", missing_project.stderr)

            missing_title = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--project", "builder",
                    "--mode", "runtime",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, missing_title.returncode)
            self.assertIn("--title", missing_title.stderr)

            promote_with_project = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--project", "builder",
                    "--promote", str(dummy),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, promote_with_project.returncode)
            self.assertIn("--promote", promote_with_project.stderr)

            promote_with_title = subprocess.run(
                [
                    sys.executable, "-B", str(NEW_SPEC),
                    "--root", str(root),
                    "--title", "Not allowed",
                    "--promote", str(dummy),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, promote_with_title.returncode)
            self.assertIn("--promote", promote_with_title.stderr)

            for extra_args in (
                ["--staged", "--output", str(root / "out.md")],
                ["--staged", "--promote", str(dummy)],
                ["--output", str(root / "out.md"), "--promote", str(dummy)],
            ):
                with self.subTest(extra_args=extra_args):
                    conflict = subprocess.run(
                        [
                            sys.executable, "-B", str(NEW_SPEC),
                            "--root", str(root),
                            *extra_args,
                        ],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(2, conflict.returncode)
                    self.assertIn("not allowed with argument", conflict.stderr)


if __name__ == "__main__":
    unittest.main()
