from pathlib import Path
import datetime as dt
import re
import subprocess
import sys
import tempfile
import unittest

from project_registry_fixture import write_project_registry

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".agents/skills"


def run(script, *args):
    return subprocess.run([sys.executable, "-B", str(script), *args], capture_output=True, text=True, timeout=30)


class RepositoryInspectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        write_project_registry(self.root, active=("sample",))
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", str(self.root / "no-hooks"))
        (self.repo / "file.md").write_text("tracked", encoding="utf-8")
        self.git("add", "file.md")
        self.git("commit", "-m", "Fixture")
        self.script = SKILLS / "deliver-change/scripts/manage_spoke_repositories.py"

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, text=True, capture_output=True, check=True)

    def command(self, *args):
        return run(self.script, *args, "--root", str(self.root), "--path", str(self.repo))

    def test_default_inspection_is_read_only(self):
        before = {p.relative_to(self.repo): (p.read_bytes(), p.stat().st_mtime_ns)
                  for p in self.repo.rglob("*") if p.is_file()}
        result = self.command()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("clean", result.stdout)
        self.assertFalse((self.root / "docs").exists())
        self.assertEqual(before, {p.relative_to(self.repo): (p.read_bytes(), p.stat().st_mtime_ns)
                                for p in self.repo.rglob("*") if p.is_file()})

    def test_snapshot_appends_to_project_and_unchanged_state_does_not_rewrite(self):
        self.assertEqual(self.command("snapshot", "--project", "sample").returncode, 0)
        memory = self.root / f"docs/session-memory/{dt.date.today()}.md"
        before = memory.read_bytes(), memory.stat().st_mtime_ns
        self.assertEqual(self.command("snapshot", "--project", "sample").returncode, 0)
        self.assertEqual((memory.read_bytes(), memory.stat().st_mtime_ns), before)
        (self.repo / "file.md").write_text("changed", encoding="utf-8")
        self.assertEqual(self.command("snapshot", "--project", "sample").returncode, 0)
        self.assertTrue(memory.read_bytes().startswith(before[0]))
        self.assertEqual(memory.read_text(encoding="utf-8").count("<!-- git-snapshot:"), 2)
        self.assertEqual({p.name for p in (self.root / "docs").iterdir()}, {"session-memory"})

    def test_git_failure_is_explicit_and_persisted_honestly(self):
        self.git("config", "core.bare", "true")
        result = self.command("snapshot", "--project", "sample")
        self.assertNotEqual(result.returncode, 0)
        text = (self.root / f"docs/session-memory/{dt.date.today()}.md").read_text(encoding="utf-8")
        self.assertIn("Inspection error", text)
        self.assertNotIn("\nclean\n", text)

    def test_snapshot_requires_project_before_any_write(self):
        self.assertNotEqual(self.command("snapshot").returncode, 0)
        self.assertFalse((self.root / "docs").exists())
        unregistered = self.command("snapshot", "--project", "stranger")
        self.assertEqual(unregistered.returncode, 2)
        self.assertIn("Unknown project 'stranger'", unregistered.stderr)
        self.assertNotIn("Repository:", unregistered.stdout)
        self.assertFalse((self.root / "docs").exists())
        self.assertNotEqual(self.command("register").returncode, 0)


class MaintenanceModeTests(unittest.TestCase):
    def test_refresh_reuses_only_valid_unchanged_schemas(self):
        script = SKILLS / "publish-builder-changes/scripts/check_hub.py"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_project_registry(root, active=("example-app",))
            (root / ".git").mkdir()
            path = root / "docs/test-reports/2026-12-20-10-01-example-app-check.md"
            path.parent.mkdir(parents=True)
            example = (SKILLS / "write-test-report/references/example.md").read_text(encoding="utf-8")
            path.write_text(example, encoding="utf-8")

            def refresh(*options):
                return run(script, "refresh", "--root", root, *options)

            initial = refresh()
            self.assertEqual(0, initial.returncode, initial.stdout + initial.stderr)
            self.assertIn("1 checked, 0 reused", initial.stdout)
            self.assertIn("0 checked, 1 reused", refresh().stdout)
            self.assertIn("1 checked, 0 reused", refresh("--full").stdout)
            cache = root / ".git/builder-schema-results.json"
            cache.write_text("invalid", encoding="utf-8")
            self.assertIn("1 checked, 0 reused", refresh().stdout)
            write_project_registry(root)
            unregistered = refresh()
            self.assertNotEqual(0, unregistered.returncode)
            self.assertIn("0 checked, 1 reused", unregistered.stdout)
            self.assertIn("Project 'example-app' is not builder", unregistered.stdout)
            write_project_registry(root, active=("example-app",))
            path.write_text(example.replace("## Test Cases", "## Missing"), encoding="utf-8")
            broken = refresh()
            self.assertNotEqual(0, broken.returncode, broken.stdout)
            self.assertIn("1 checked, 0 reused", broken.stdout)
            self.assertIn("Test Cases", broken.stdout)
            self.assertNotEqual(0, refresh().returncode)


    def test_check_read_only_and_refresh_only_three_folders(self):
        script = SKILLS / "publish-builder-changes/scripts/check_hub.py"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            def snapshot():
                return {p.relative_to(root): (p.read_bytes(), p.stat().st_mtime_ns)
                        for p in root.rglob("*") if p.is_file()}
            self.assertNotEqual(run(script, "--root", temp).returncode, 0)
            self.assertEqual(list(root.iterdir()), [])
            registry_missing = run(script, "refresh", "--root", temp)
            self.assertNotEqual(registry_missing.returncode, 0)
            self.assertIn("Spoke registry not found", registry_missing.stdout)
            write_project_registry(root, active=("sample",))
            result = run(script, "refresh", "--root", temp)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual({p.name for p in (root / "docs").iterdir()},
                             {"specs", "implementation-plans", "test-reports", "session-memory"})
            memory = root / "docs/session-memory/2099-01-01.md"
            memory.write_text("# 2099-01-01 Session Memory\n\n## 2099-01-01 09:00 - Progress\n\n**Project:** sample\n\nEvidence.\n",
                              encoding="utf-8")
            before = snapshot()
            self.assertNotEqual(run(script, "check", "--root", temp).returncode, 0)
            self.assertEqual(snapshot(), before)
            self.assertEqual(run(script, "refresh", "--root", temp).returncode, 0)
            before = snapshot()
            self.assertEqual(run(script, "check", "--root", temp).returncode, 0)
            self.assertEqual(snapshot(), before)
            self.assertIn("- [2099-01-01](2099-01-01.md) - sample",
                          (memory.parent / "index.md").read_text(encoding="utf-8"))
            unregistered = memory.parent / "2099-01-02.md"
            unregistered.write_text("# 2099-01-02 Session Memory\n\n## 2099-01-02 09:00 - Visit\n\n"
                                    "**Project:** stranger\n\nEvidence.\n", encoding="utf-8")
            unregistered_result = run(script, "refresh", "--root", temp)
            self.assertNotEqual(unregistered_result.returncode, 0)
            self.assertIn("memory project 'stranger' is not builder", unregistered_result.stdout)
            unregistered.unlink()
            undated = memory.parent / "sample.md"
            undated.write_text("# Permanent project history\n", encoding="utf-8")
            self.assertNotEqual(run(script, "refresh", "--root", temp).returncode, 0)
            undated.unlink()
            per_project = memory.parent / "2099-01-03-sample.md"
            per_project.write_text("# Per-project day", encoding="utf-8")
            per_project_result = run(script, "refresh", "--root", temp)
            self.assertNotEqual(per_project_result.returncode, 0)
            self.assertIn("memory filename must use YYYY-MM-DD.md", per_project_result.stdout)
            per_project.unlink()
            (root / "docs/active.md").write_text("# Stale dashboard", encoding="utf-8")
            self.assertNotEqual(run(script, "check", "--root", temp).returncode, 0)


class SkillDiscoveryTests(unittest.TestCase):
    def test_implementation_has_one_route_without_file_count_exceptions(self):
        retired = re.compile(r"fast[- ]track|full[- ](?:loop|track)|both (?:delivery )?tracks|three deliverable files", re.I)
        instructions = [ROOT / "AGENTS.md", *SKILLS.glob("*/SKILL.md"), *SKILLS.glob("*/agents/openai.yaml"),
                        *SKILLS.glob("*/references/*.md")]
        for path in instructions:
            with self.subTest(path=path):
                self.assertIsNone(retired.search(path.read_text(encoding="utf-8")), str(path))

    def test_every_delivery_verifies_before_combined_review_and_publication(self):
        workflow = (SKILLS / "deliver-change/SKILL.md").read_text(encoding="utf-8")
        steps = workflow.split("## Steps\n", 1)[1].split("\n## ", 1)[0]
        headings = re.findall(r"^### (.+)$", steps, re.MULTILINE)
        self.assertEqual(headings, [
            "1. Write or update the spec", "2. Independently review the spec", "3. Implement",
            "4. Verify every acceptance criterion", "5. Independently review the implementation and evidence",
            "6. Publish and confirm delivery",
        ])
        coordination = (SKILLS / "deliver-change/references/coordination.md").read_text(encoding="utf-8")
        self.assertIn("implementation and evidence together after verification", coordination)
        self.assertNotRegex(coordination, r"(?i)verification[^.]*follow[s]? implementation review")
        verification, review = steps.split("### 4. ", 1)[1].split("### 5. ", 1)
        self.assertIn("verify-local-app", verification)
        self.assertIn("native checks", verification)
        self.assertIn("did not implement or verify", review.split("### 6. ", 1)[0])

    def test_discovery_is_exact_and_active_links_resolve(self):
        expected = {"chief-of-staff", "deliver-change", "write-implementation-plan",
                    "write-test-report", "write-simplified-technical-english",
                    "publish-builder-changes", "publish-spoke-changes", "verify-local-app", "write-chris-street-style-code",
                    "review-code-quality", "review-pull-request", "save-session-memory"}
        self.assertEqual({p.name for p in SKILLS.iterdir() if p.is_dir()}, expected)
        self.assertEqual({p.parent.name for p in SKILLS.glob("*/SKILL.md")}, expected)
        self.assertEqual({p.parents[1].name for p in SKILLS.glob("*/agents/openai.yaml")}, expected)
        for name in expected:
            folder = SKILLS / name
            for path in folder.rglob("*.md"):
                content = path.read_text(encoding="utf-8")
                prose_outside_code_fences = re.sub(r"^```.*?^```", "", content, flags=re.MULTILINE | re.DOTALL)
                for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", prose_outside_code_fences):
                    if "://" not in target and not target.startswith("#"):
                        self.assertTrue((path.parent / target.split("#", 1)[0]).exists(), f"{path}: {target}")
                for command in re.findall(r"\.agents/skills/[a-z0-9-]+/scripts/[a-z0-9_]+\.py", content):
                    self.assertTrue((ROOT / command).is_file(), f"{path}: {command}")

    def test_document_writers_link_to_shared_writing_skill(self):
        document_writers = (
            "deliver-change", "publish-spoke-changes", "review-code-quality", "review-pull-request",
            "save-session-memory", "verify-local-app",
            "write-chris-street-style-code", "write-implementation-plan", "write-test-report",
        )
        for writer in document_writers:
            with self.subTest(writer=writer):
                instructions = (SKILLS / writer / "SKILL.md").read_text(encoding="utf-8")
                link_targets = re.findall(r"\[[^\]]+\]\(([^)]+)\)", instructions)
                self.assertIn("../write-simplified-technical-english/SKILL.md", link_targets)

    def test_quality_review_sources_are_reachable_from_the_pr_skill(self):
        review_chain = (
            ("review-pull-request", "../review-code-quality/SKILL.md"),
            ("review-code-quality", "https://github.com/cursor/plugins/blob/main/"
                                    "cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md"),
        )
        for skill, source in review_chain:
            with self.subTest(skill=skill):
                instructions = (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(source, re.findall(r"\[[^\]]+\]\(([^)]+)\)", instructions))

    def test_every_skill_allows_implicit_invocation(self):
        policy_pattern = re.compile(r"^policy:\n(?:[ \t]+.*\n)*?[ \t]+allow_implicit_invocation: true$", re.MULTILINE)
        skills_without_policy = sorted(
            metadata_path.parents[1].name
            for metadata_path in SKILLS.glob("*/agents/openai.yaml")
            if not policy_pattern.search(metadata_path.read_text(encoding="utf-8"))
        )
        self.assertEqual(skills_without_policy, [])

    def test_claude_reads_the_same_skills_folder_through_a_symlink(self):
        claude_skills = ROOT / ".claude/skills"
        self.assertTrue(claude_skills.is_symlink(), "Enable symlinks (see README) and re-checkout .claude/skills")
        self.assertEqual(claude_skills.resolve(), SKILLS.resolve())
        self.assertIn("@AGENTS.md", (ROOT / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_validation_rejects_claude_skills_that_are_not_the_shared_link(self):
        validate = SKILLS / "publish-builder-changes/scripts/validate_hub_state.py"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".agents/skills").mkdir(parents=True)
            (root / ".claude").mkdir()
            (root / ".claude/skills").write_text("../.agents/skills", encoding="utf-8")
            result = run(validate, "--root", temp)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("must be a symlink", result.stdout)


if __name__ == "__main__":
    unittest.main()
