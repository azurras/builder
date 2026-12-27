import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from spoke_worktrees import (
    PORT_BLOCK_SIZE,
    PORT_SCAN_END,
    PORT_SCAN_START,
    allocate_free_port,
    create_worker_worktree,
    list_worker_worktrees,
    remove_worker_worktree,
    remove_worktree,
    slots_registry_path,
)

SCRIPT = ROOT / ".agents/skills/deliver-change/scripts/manage_spoke_repositories.py"
REPOSITORY = "https://github.com/example/site.dev.git"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def parse_env_file(env_path: Path) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for line in env_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        key, _, value = line.partition("=")
        parsed[key] = value
    return parsed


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
        self.assertEqual(PORT_BLOCK_SIZE - 1, len(slot["aux_ports"]))
        self.assertEqual("site-dev-cli-worker", slot["compose_project"])
        self.assertTrue(Path(slot["env_file"]).is_file())
        self.assertTrue((Path(slot["scratch_dir"]) / "data").is_dir())

    def test_consecutive_worktrees_allocate_disjoint_port_blocks_and_env_bundles(self):
        first = create_worker_worktree(self.checkout, "worker-alpha", "main")
        second = create_worker_worktree(self.checkout, "worker-beta", "main")

        first_block = (first.port, *first.aux_ports)
        second_block = (second.port, *second.aux_ports)
        self.assertEqual(PORT_BLOCK_SIZE, len(first_block))
        self.assertEqual(PORT_BLOCK_SIZE, len(second_block))
        self.assertEqual(tuple(range(first.port, first.port + PORT_BLOCK_SIZE)), first_block)
        self.assertEqual(tuple(range(second.port, second.port + PORT_BLOCK_SIZE)), second_block)
        self.assertTrue(all(PORT_SCAN_START <= port <= PORT_SCAN_END for port in first_block + second_block))
        self.assertTrue(set(first_block).isdisjoint(set(second_block)))

        for slot in (first, second):
            self.assertIsNotNone(slot.env_file)
            self.assertTrue(slot.env_file.is_file())
            data_dir = slot.scratch_dir / "data"
            self.assertTrue(data_dir.is_dir())
            expected_compose = f"site-dev-{slot.name}"
            self.assertEqual(expected_compose, slot.compose_project)

            env_values = parse_env_file(slot.env_file)
            self.assertEqual(
                {
                    "PORT": str(slot.port),
                    "AUX_PORT_1": str(slot.aux_ports[0]),
                    "AUX_PORT_2": str(slot.aux_ports[1]),
                    "AUX_PORT_3": str(slot.aux_ports[2]),
                    "SCRATCH_DIR": str(slot.scratch_dir),
                    "DATA_DIR": str(data_dir),
                    "COMPOSE_PROJECT_NAME": expected_compose,
                    "WORKTREE_PATH": str(slot.path),
                    "WORKTREE_BRANCH": slot.branch,
                },
                env_values,
            )

        registry = json.loads(slots_registry_path(first.path.parent).read_text(encoding="utf-8"))
        self.assertEqual({"worker-alpha", "worker-beta"}, set(registry["slots"].keys()))
        self.assertEqual(first.port, registry["slots"]["worker-alpha"]["port"])
        self.assertEqual(list(first.aux_ports), registry["slots"]["worker-alpha"]["aux_ports"])
        self.assertEqual(second.port, registry["slots"]["worker-beta"]["port"])
        self.assertEqual(list(second.aux_ports), registry["slots"]["worker-beta"]["aux_ports"])

    def test_orphan_lease_reconciliation_drops_manually_deleted_worktree(self):
        orphan = create_worker_worktree(self.checkout, "worker-orphan", "main")
        registry_path = slots_registry_path(orphan.path.parent)
        initial_registry = json.loads(registry_path.read_text(encoding="utf-8"))
        self.assertIn("worker-orphan", initial_registry["slots"])

        shutil.rmtree(orphan.path)

        fresh = create_worker_worktree(self.checkout, "worker-fresh", "main")
        reconciled = json.loads(registry_path.read_text(encoding="utf-8"))
        self.assertNotIn("worker-orphan", reconciled["slots"])
        self.assertIn("worker-fresh", reconciled["slots"])
        self.assertEqual(orphan.port, fresh.port)

    def test_remove_worker_worktree_enforces_guards_and_releases_leases(self):
        keeper = create_worker_worktree(self.checkout, "worker-keep", "main")
        target = create_worker_worktree(self.checkout, "worker-target", "main")
        registry_path = slots_registry_path(target.path.parent)

        # Untracked file refused without force
        untracked = target.path / "notes.txt"
        untracked.write_text("temp\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "untracked"):
            remove_worker_worktree(self.checkout, "worker-target", "main")
        untracked.unlink()

        # Dirty tracked file refused without force
        readme = target.path / "README.md"
        readme.write_text("modified\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "tracked changes"):
            remove_worker_worktree(self.checkout, "worker-target", "main")
        readme.write_text("site\n", encoding="utf-8")

        # Unmerged commit refused without force
        feature = target.path / "feature.txt"
        feature.write_text("feature\n", encoding="utf-8")
        git(target.path, "add", "feature.txt")
        git(target.path, "commit", "-m", "Add feature")
        with self.assertRaisesRegex(ValueError, "not merged"):
            remove_worker_worktree(self.checkout, "worker-target", "main")

        # Merge feature into main and update origin/main, then test lock guard
        git(self.checkout, "merge", "--ff-only", target.branch)
        git(self.checkout, "update-ref", "refs/remotes/origin/main", "main")
        git(self.checkout, "worktree", "lock", str(target.path))
        with self.assertRaisesRegex(ValueError, "locked"):
            remove_worker_worktree(self.checkout, "worker-target", "main")
        git(self.checkout, "worktree", "unlock", str(target.path))

        # Clean merged worktree removes cleanly and drops its lease while preserving keeper
        outcome = remove_worker_worktree(self.checkout, "worker-target", "main")
        self.assertEqual("removed worktree and branch work/worker-target", outcome)
        self.assertFalse(target.path.exists())
        self.assertFalse(target.scratch_dir.exists())
        self.assertEqual("", git(self.checkout, "branch", "--list", target.branch))
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        self.assertEqual({"worker-keep"}, set(registry["slots"].keys()))

        # Dirty and locked slot succeeds with force=True
        (keeper.path / "README.md").write_text("dirty\n", encoding="utf-8")
        git(self.checkout, "worktree", "lock", str(keeper.path))
        forced = remove_worker_worktree(self.checkout, "worker-keep", "main", force=True)
        self.assertEqual("removed worktree and branch work/worker-keep", forced)
        self.assertFalse(keeper.path.exists())
        self.assertFalse(keeper.scratch_dir.exists())
        registry_after = json.loads(registry_path.read_text(encoding="utf-8"))
        self.assertEqual({}, registry_after["slots"])

    def test_remove_worktree_directly_releases_slot_lease(self):
        slot = create_worker_worktree(self.checkout, "worker-pruned", "main")
        registry_path = slots_registry_path(slot.path.parent)
        active = list_worker_worktrees(self.checkout)
        self.assertEqual(1, len(active))

        outcome = remove_worktree(self.checkout, active[0], "main")
        self.assertEqual("removed worktree and branch work/worker-pruned", outcome)
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        self.assertEqual({}, registry["slots"])

    def test_cli_remove_worktree_safe_and_forced(self):
        created = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "create-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "cli-clean",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, created.returncode, created.stderr)
        clean_slot = json.loads(created.stdout)
        clean_path = Path(clean_slot["path"])
        clean_scratch = Path(clean_slot["scratch_dir"])
        registry_path = slots_registry_path(clean_path.parent)

        # Dirty worktree refused without --force
        (clean_path / "README.md").write_text("dirty\n", encoding="utf-8")
        refused_dirty = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "remove-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "cli-clean",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(2, refused_dirty.returncode)
        self.assertIn("tracked changes", refused_dirty.stderr)
        (clean_path / "README.md").write_text("site\n", encoding="utf-8")

        # Clean merged worktree removed cleanly
        removed = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "remove-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "cli-clean",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, removed.returncode, removed.stderr)
        self.assertIn("removed worktree and branch work/cli-clean", removed.stdout)
        self.assertFalse(clean_path.exists())
        self.assertFalse(clean_scratch.exists())
        self.assertEqual({}, json.loads(registry_path.read_text(encoding="utf-8"))["slots"])

        # Dirty + locked + unmerged worktree refused without --force, removed with --force
        created_dirty = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "create-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "cli-dirty",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, created_dirty.returncode, created_dirty.stderr)
        dirty_slot = json.loads(created_dirty.stdout)
        dirty_path = Path(dirty_slot["path"])
        dirty_scratch = Path(dirty_slot["scratch_dir"])
        (dirty_path / "extra.txt").write_text("untracked\n", encoding="utf-8")
        git(self.checkout, "worktree", "lock", str(dirty_path))

        refused_locked = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "remove-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "cli-dirty",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(2, refused_locked.returncode)
        self.assertIn("locked", refused_locked.stderr)

        forced = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "remove-worktree", "--root", str(self.builder), "--spoke", "site-dev",
                "--worker", "cli-dirty", "--force",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, forced.returncode, forced.stderr)
        self.assertIn("removed worktree and branch work/cli-dirty", forced.stdout)
        self.assertFalse(dirty_path.exists())
        self.assertFalse(dirty_scratch.exists())
        self.assertEqual({}, json.loads(registry_path.read_text(encoding="utf-8"))["slots"])

    def test_cli_create_worktree_reports_shared_venv_dir_and_remove_preserves_it(self):
        first_created = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "create-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "venv-one",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, first_created.returncode, first_created.stderr)
        first_slot = json.loads(first_created.stdout)
        expected_venv = (Path(first_slot["path"]).parent / ".venv").resolve()
        self.assertEqual(str(expected_venv), first_slot["shared_venv_dir"])

        expected_venv.mkdir(parents=True, exist_ok=True)
        marker = expected_venv / "marker.txt"
        marker.write_text("requirements-sha256\n", encoding="utf-8")

        second_created = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "create-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "venv-two",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, second_created.returncode, second_created.stderr)
        second_slot = json.loads(second_created.stdout)
        self.assertEqual(str(expected_venv), second_slot["shared_venv_dir"])

        first_removed = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "remove-worktree", "--root", str(self.builder), "--spoke", "site-dev", "--worker", "venv-one",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, first_removed.returncode, first_removed.stderr)
        self.assertTrue(marker.is_file())

        second_removed = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "remove-worktree", "--root", str(self.builder), "--spoke", "site-dev",
                "--worker", "venv-two", "--force",
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, second_removed.returncode, second_removed.stderr)
        self.assertTrue(marker.is_file())


if __name__ == "__main__":
    unittest.main()
