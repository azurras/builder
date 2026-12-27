from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from spec_fixture import reviewed_spec
from change_spec import contract_id

SPEC_PATH = "docs/specs/2026-12-20-09-00-site-dev-footer.md"

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / ".agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py"
SAMPLE_REPORT = ROOT / "docs/verification-reports/2026-10-04-software-handoff-removal-runtime-verification.md"
REPORT_PATH = "docs/verification-reports/2026-10-04-sample-runtime-verification.md"
SPOKE_REPOSITORY = "https://github.com/example/site.dev.git"


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def init_repository(repo, origin):
    repo.mkdir(parents=True)
    for args in (("init", "-b", "main"), ("config", "user.name", "Fixture"),
                 ("config", "user.email", "fixture@example.invalid"), ("config", "commit.gpgsign", "false"),
                 ("config", "core.autocrlf", "false"), ("remote", "add", "origin", origin)):
        git(repo, *args)


def commit_file(repo, relative_path, text, message):
    file_path = repo / relative_path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(text, encoding="utf-8")
    git(repo, "add", relative_path)
    git(repo, "commit", "-m", message)


def mark_published(repo, branch="main"):
    """Stand in for a push: point origin/<branch> at HEAD without a network remote."""
    git(repo, "update-ref", f"refs/remotes/origin/{branch}", "HEAD")


def with_passing_cases(report, cases):
    rows = []
    for line in cases.splitlines():
        number, description = line.split(". **", 1)
        label = description.split(":**", 1)[0]
        rows.append(f"| {number} | {label} | ✅ PASS | verified |")
    for section, body in (("Test Cases", cases), ("Pass / Fail", "\n".join(rows))):
        start = report.index(f"## {section}\n") + len(f"## {section}\n")
        end = report.index("\n## ", start)
        report = report[:start] + body + "\n" + report[end:]
    return report


def with_candidate(report, revision):
    start = report.index("## Branch")
    end = report.index("\n## ", start)
    return report[:start] + f"## Branch\n`codex/footer` at `{revision}`\n" + report[end:]


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        workspace = Path(self.temp.name).resolve()
        self.builder = workspace / "builder"
        self.spoke = workspace / "site.dev"
        init_repository(self.spoke, SPOKE_REPOSITORY)
        commit_file(self.spoke, "README.md", "site\n", "Base")
        mark_published(self.spoke)
        git(self.spoke, "switch", "-c", "codex/footer-20261004")
        commit_file(self.spoke, "README.md", "site with footer\n", "Change footer")
        self.candidate = git(self.spoke, "rev-parse", "HEAD")
        init_repository(self.builder, "git@github.com:example/builder.git")
        registry = {"spokes": [{"slug": "site-dev", "name": "site.dev", "repository": SPOKE_REPOSITORY,
                                "defaultBranch": "main", "description": "Sample spoke"}]}
        commit_file(self.builder, "spokes.json", json.dumps(registry), "Register spoke")

        self.save_spec()

    def save_spec(self, **options):
        path = self.builder / SPEC_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(reviewed_spec(self.candidate, **options), encoding="utf-8")

    def publish_report(self, *, candidate_text=None, status="complete", project="site-dev"):
        sample_text = SAMPLE_REPORT.read_text(encoding="utf-8")
        status_section = sample_text.split("## Document Status", 1)[1].split("##", 1)[0]
        project_section = f"## Project\n{project}\n\n" if project is not None else ""
        report_text = sample_text.replace(status_section, f"\n{status}\n\n{project_section}", 1)
        report_text = with_passing_cases(report_text, "1. **Footer [AC-1]:** renders.")
        named_candidate = self.candidate if candidate_text is None else candidate_text
        fingerprint = contract_id((self.builder / SPEC_PATH).read_text(encoding="utf-8"))
        report_text = report_text.replace("## Evidence\n", f"## Evidence\nSpec {fingerprint}\n")
        commit_file(self.builder, REPORT_PATH, with_candidate(report_text, named_candidate), "Report")
        mark_published(self.builder)

    def preflight(self, *extra_args, report=REPORT_PATH, spec=SPEC_PATH):
        options = ["--spec", spec] if spec else []
        if report:
            options.extend(["--report", report])
        return subprocess.run([sys.executable, "-B", str(SCRIPT), "--spoke", "site-dev", "--path", str(self.spoke),
                               *options, "--root", str(self.builder), *extra_args],
                              capture_output=True, text=True, encoding="utf-8", timeout=30)

    def assert_fails_check(self, check_name, expected_detail):
        result = self.preflight()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, rf"\[FAIL\] {check_name}: .*{expected_detail}")

    def test_ready_branch_prints_proof_for_pull_request(self):
        self.publish_report()
        result = self.preflight()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("[FAIL]", result.stdout)
        self.assertIn(f"Candidate {self.candidate} is ready", result.stdout)
        self.assertIn("| AC-1 | Inspect view 1. | PASS | Footer visible", result.stdout)

    def test_scope_cannot_be_replaced_by_a_count_or_plan(self):
        for options in ((), ("--criteria-count", "1"), ("--plan", "old.md"), ("--no-runtime-plan", "old.md")):
            self.assertEqual(2, self.preflight(*options, spec=None).returncode)

    def test_all_reviewed_criteria_are_required(self):
        self.save_spec(count=2)
        self.publish_report()
        self.assert_fails_check("report", "missing coverage for AC-2")

    def test_native_reason_must_be_reviewed_and_candidate_bound(self):
        self.assertEqual(self.preflight(report=None).returncode, 1)
        self.save_spec(mode="native | Only documentation changed.")
        result = self.preflight(report=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.save_spec(mode="native | ")
        self.assertEqual(self.preflight(report=None).returncode, 1)
        self.save_spec(mode="native | Only documentation changed.", project="other")
        self.assertEqual(self.preflight(report=None).returncode, 1)
        self.save_spec(mode="native | Only documentation changed.")
        commit_file(self.spoke, "README.md", "later", "Change head")
        self.assertEqual(self.preflight(report=None).returncode, 1)

    def test_candidate_in_output_cannot_override_a_stale_branch(self):
        self.publish_report(candidate_text="0000000")
        original = (self.builder / REPORT_PATH).read_text(encoding="utf-8")
        output = f"\n```text\n## Branch\n`other` at `{self.candidate}`\n```\n"
        commit_file(self.builder, REPORT_PATH, original + output, "Include output with a different revision")
        mark_published(self.builder)
        self.assert_fails_check("report", "does not name candidate")

    def test_origin_mismatch_stops_before_other_checks(self):
        self.publish_report()
        git(self.spoke, "remote", "set-url", "origin", "https://github.com/someone-else/site.dev.git")
        result = self.preflight()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.count("[FAIL]"), 1)
        self.assertIn("does not match registered", result.stdout)

    def test_default_branch_and_detached_head_are_refused(self):
        self.publish_report()
        git(self.spoke, "switch", "main")
        self.assert_fails_check("branch", "on default branch main")
        git(self.spoke, "switch", "--detach", self.candidate)
        self.assert_fails_check("branch", "detached")

    def test_modified_tracked_file_is_refused_but_untracked_file_is_not(self):
        self.publish_report()
        (self.spoke / "notes.txt").write_text("scratch", encoding="utf-8")
        self.assertEqual(self.preflight().returncode, 0)
        (self.spoke / "README.md").write_text("edited after verification\n", encoding="utf-8")
        self.assert_fails_check("committed candidate", "not the verified candidate")

    def test_branch_without_new_commits_is_refused(self):
        self.publish_report()
        mark_published(self.spoke)
        self.assert_fails_check("commits ahead", "no commits ahead of origin/main")

    def test_local_report_must_match_reviewed_contract(self):
        self.publish_report()
        git(self.builder, "update-ref", "refs/remotes/origin/main", "HEAD~1")
        self.assertEqual(self.preflight().returncode, 0)
        self.save_spec(count=2)
        self.assert_fails_check("report", "Render evidence against this spec")

    def test_report_must_name_candidate_and_be_complete(self):
        self.publish_report(candidate_text="0000000")
        self.assert_fails_check("report", f"does not name candidate {self.candidate[:7]}")
        self.publish_report(status="draft")
        self.assert_fails_check("report", "Document Status is draft, not complete")

    def test_report_project_must_be_the_spoke(self):
        self.publish_report(project="other-site")
        self.assert_fails_check("report", "report Project is other-site, expected site-dev")
        self.publish_report(project="site-dev")
        result = self.preflight()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("[pass] report: Complete coverage for site-dev", result.stdout)

    def test_fetch_refreshes_origin_refs_before_checking(self):
        self.publish_report()
        spoke_origin = self.spoke.parent / "site-origin.git"
        builder_origin = self.spoke.parent / "builder-origin.git"
        registry = {"spokes": [{"slug": "site-dev", "name": "site.dev", "repository": spoke_origin.as_uri(),
                                "defaultBranch": "main", "description": "Sample spoke"}]}
        commit_file(self.builder, "spokes.json", json.dumps(registry), "Register local origin")
        for bare, repo in ((spoke_origin, self.spoke), (builder_origin, self.builder)):
            git(repo.parent, "init", "--bare", "-b", "main", str(bare))
            git(repo, "push", "--quiet", str(bare), "main:main")
            git(repo, "remote", "set-url", "origin", bare.as_uri())
        # Stale view: origin/main locally claims the candidate is already published.
        git(self.spoke, "update-ref", "refs/remotes/origin/main", self.candidate)

        stale = self.preflight()
        fetched = self.preflight("--fetch")

        self.assertIn("[FAIL] commits ahead", stale.stdout)
        self.assertEqual(fetched.returncode, 0, fetched.stdout + fetched.stderr)

    def test_fetch_failure_stops_before_checks(self):
        self.publish_report()
        missing_origin = (self.spoke.parent / "missing-origin.git").as_uri()
        registry = {"spokes": [{"slug": "site-dev", "name": "site.dev", "repository": missing_origin,
                                "defaultBranch": "main", "description": "Sample spoke"}]}
        commit_file(self.builder, "spokes.json", json.dumps(registry), "Register missing origin")
        git(self.spoke, "remote", "set-url", "origin", missing_origin)

        result = self.preflight("--fetch")

        self.assertEqual(result.returncode, 2)
        self.assertIn("git fetch origin failed", result.stderr)
        self.assertNotIn("[pass]", result.stdout)

    def test_retired_report_path_is_rejected(self):
        result = self.preflight(report="docs/test-reports/2026-10-04-sample-runtime-verification.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn("docs/verification-reports", result.stderr)

    def test_report_path_outside_verification_reports_is_rejected(self):
        result = self.preflight(report="docs/specs/2026-10-04-builder.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn("docs/verification-reports", result.stderr)

    def test_staged_spec_under_builder_staging_is_accepted(self):
        staged_spec = ".git/builder-staging/2026-12-27-09-00-site-dev-footer.md"
        staged_path = self.builder / staged_spec
        staged_path.parent.mkdir(parents=True, exist_ok=True)
        staged_path.write_text(reviewed_spec(self.candidate), encoding="utf-8")
        self.publish_report()

        result = self.preflight(spec=staged_spec)

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"Candidate {self.candidate} is ready", result.stdout)

    def test_invalid_spec_paths_are_rejected(self):
        self.publish_report()
        invalid_paths = (
            "docs/specs/nested/2026-12-20-09-00-site-dev-footer.md",
            ".git/builder-staging/nested/2026-12-27-09-00-site-dev-footer.md",
            "docs/specs/../specs/2026-12-20-09-00-site-dev-footer.md",
            ".git/builder-staging/../builder-staging/2026-12-27-09-00-site-dev-footer.md",
            "../escape.md",
            "docs/other/2026-12-20-09-00-site-dev-footer.md",
            ".git/builder-staging/notes.txt",
            "docs/specs/index.md",
            ".git/builder-staging/index.md",
            str((self.builder / SPEC_PATH).resolve()),
            "C:docs/specs/2026-12-20-09-00-site-dev-footer.md",
        )
        for bad_spec in invalid_paths:
            with self.subTest(bad_spec=bad_spec):
                result = self.preflight(spec=bad_spec)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn("docs/specs or .git/builder-staging", result.stderr)

    def test_spec_directory_and_symlink_escape_are_rejected(self):
        self.publish_report()
        dir_spec = ".git/builder-staging/folder.md"
        (self.builder / dir_spec).mkdir(parents=True, exist_ok=True)
        dir_result = self.preflight(spec=dir_spec)
        self.assertEqual(dir_result.returncode, 2, dir_result.stdout + dir_result.stderr)
        self.assertIn("not a file", dir_result.stderr)

        outside_spec = self.builder.parent / "outside.md"
        outside_spec.write_text(reviewed_spec(self.candidate), encoding="utf-8")
        symlink_spec = ".git/builder-staging/link.md"
        symlink_path = self.builder / symlink_spec
        try:
            symlink_path.symlink_to(outside_spec)
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"symlink creation unavailable: {error}")
        link_result = self.preflight(spec=symlink_spec)
        self.assertEqual(link_result.returncode, 2, link_result.stdout + link_result.stderr)
        self.assertIn("symlink", link_result.stderr)
