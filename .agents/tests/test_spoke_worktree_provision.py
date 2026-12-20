import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from spoke_worktrees import (
    allocate_free_port,
    create_worker_worktree,
    list_worker_worktrees,
)

SCRIPT = ROOT / ".agents/skills/deliver-change/scripts/manage_spoke_repositories.py"
REPOSITORY = "https://github.com/example/site.dev.git"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


class WorktreeProvisionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name).resolve()
        self.builder = self.workspace / "builder"
        self.builder.mkdir()
        (self.builder / "spokes.json").write_text(
            json.dumps({
                "spokes": [{
                    "slug": "site-dev",
                    "name": "site.dev",
                    "repository": REPOSITORY,
                    "defaultBranch": "main",
                    "description": "Test spoke.",
                }],
                "projects": [],
            }),
            encoding="utf-8",
        )
        self.checkout = self.workspace / "site.dev"
        self.checkout.mkdir()
        for args in (
            ("init", "-b", "main"),
            ("config", "user.name", "Fixture"),
            ("config", "user.email", "fixture@example.invalid"),
            ("config", "commit.gpgsign", "false"),
            ("remote", "add", "origin", REPOSITORY),
        ):
            git(self.checkout, *args)
        (self.checkout / "README.md").write_text("site\n", encoding="utf-8")
        git(self.checkout, "add", "README.md")
        git(self.checkout, "commit", "-m", "Base")
        git(self.checkout, "update-ref", "refs/remotes/origin/main", "main")
        (self.builder / "spokes.local.json").write_text(
            json.dumps({"site-dev": str(self.checkout)}), encoding="utf-8"
        )

    def test_create_and_list_worker_worktree_allocates_isolated_slot(self):
        slot = create_worker_worktree(self.checkout, "worker-alpha", "main")
        self.assertEqual("worker-alpha", slot.name)
        self.assertEqual("work/worker-alpha", slot.branch)
        self.assertEqual("origin/main", slot.base_ref)
        self.assertTrue(slot.path.is_dir())
        self.assertTrue(slot.scratch_dir.is_dir())
        self.assertGreater(slot.port, 0)
        self.assertLessEqual(slot.port, 65535)
        self.assertIn("site.dev-worktrees", str(slot.path))

        active = list_worker_worktrees(self.checkout)
        self.assertEqual(1, len(active))
        self.assertEqual(slot.path, active[0].path)
        self.assertEqual("work/worker-alpha", active[0].branch)

    def test_provision_rejects_invalid_slugs_collisions_and_linked_roots(self):
        for bad_slug in ("../escape", "Bad_Case", "a/b", "", "-leading"):
            with self.subTest(bad_slug=bad_slug):
                with self.assertRaisesRegex(ValueError, "Invalid worker name"):
                    create_worker_worktree(self.checkout, bad_slug, "main")

        slot = create_worker_worktree(self.checkout, "worker-one", "main")
        with self.assertRaisesRegex(ValueError, "already exists"):
            create_worker_worktree(self.checkout, "worker-one", "main")
        with self.assertRaisesRegex(ValueError, "branch already exists"):
            create_worker_worktree(self.checkout, "worker-two", "main", branch="work/worker-one")
        with self.assertRaisesRegex(ValueError, "linked worktree"):
            create_worker_worktree(slot.path, "nested", "main")

    def test_allocate_free_port_returns_valid_ephemeral_port(self):
        port = allocate_free_port()
        self.assertGreater(port, 0)
        self.assertLessEqual(port, 65535)

    def test_cli_create_worktree_and_list_worktrees(self):
        created = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "create-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "cli-worker",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, created.returncode, created.stderr)
        slot = json.loads(created.stdout)
        self.assertEqual("cli-worker", slot["name"])
        self.assertEqual("work/cli-worker", slot["branch"])
        self.assertTrue(Path(slot["path"]).is_dir())
        self.assertTrue(Path(slot["scratch_dir"]).is_dir())

        listed = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "list-worktrees", "--root", str(self.builder), "--spoke", "site-dev",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, listed.returncode, listed.stderr)
        self.assertIn("cli-worker", listed.stdout)
        self.assertIn("work/cli-worker", listed.stdout)


if __name__ == "__main__":
    unittest.main()
