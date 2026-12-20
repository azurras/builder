from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/skills/publish-builder-changes/scripts"))
from validate_hub_state import (
    validate_doc_and_skill_links,
    validate_portable_paths,
    validate_single_root_policy,
    validate_skill_frontmatter,
    validate_skill_metadata,
)


class HubGuardrailTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()

    def write(self, relative: str, content: str) -> Path:
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def write_valid_skill(self, name: str = "demo-skill") -> None:
        self.write(
            f".agents/skills/{name}/SKILL.md",
            f"---\nname: {name}\ndescription: Demo skill.\n---\n\nSee [guide](references/guide.md).\n",
        )
        self.write(f".agents/skills/{name}/references/guide.md", "# Guide\n")
        self.write(
            f".agents/skills/{name}/agents/openai.yaml",
            (
                "interface:\n"
                '  display_name: "Demo Skill"\n'
                '  short_description: "Run demo skill"\n'
                f'  default_prompt: "Use ${name} to run the demo."\n\n'
                "policy:\n"
                "  allow_implicit_invocation: true\n"
            ),
        )

    def test_doc_and_skill_links_detect_broken_targets_with_line_and_repair(self):
        self.write_valid_skill()
        self.write("AGENTS.md", "# Policy\n\nSee [ok](README.md).\n")
        self.write("README.md", "# Hub\n\nSee [skill](.agents/skills/demo-skill/SKILL.md).\n")

        valid_errors: list[str] = []
        validate_doc_and_skill_links(self.root, valid_errors)
        self.assertEqual([], valid_errors)

        self.write("AGENTS.md", "# Policy\n```md\n[ignored](missing.md)\n```\nSee [bad](missing.md).\n")
        self.write("README.md", "Broken [doc](gone.md).\n")
        self.write(
            ".agents/skills/demo-skill/SKILL.md",
            "---\nname: demo-skill\ndescription: Demo.\n---\nSee [bad](references/absent.md).\n",
        )
        self.write(".agents/skills/demo-skill/references/guide.md", "See [bad](other.md).\n")

        errors: list[str] = []
        validate_doc_and_skill_links(self.root, errors)
        self.assertEqual(4, len(errors))
        self.assertTrue(any("AGENTS.md:5:" in error and "broken local link missing.md" in error for error in errors))
        self.assertTrue(any("README.md:1:" in error and "gone.md" in error for error in errors))
        self.assertTrue(any("SKILL.md:5:" in error and "references/absent.md" in error for error in errors))
        self.assertTrue(any("guide.md:1:" in error and "other.md" in error for error in errors))
        for error in errors:
            self.assertIn("Update or remove", error)

    def test_single_root_policy_rejects_reintroduced_claude_md(self):
        ok_errors: list[str] = []
        validate_single_root_policy(self.root, ok_errors)
        self.assertEqual([], ok_errors)

        self.write("CLAUDE.md", "@AGENTS.md\n")
        bad_errors: list[str] = []
        validate_single_root_policy(self.root, bad_errors)
        self.assertEqual(1, len(bad_errors))
        self.assertIn("Remove CLAUDE.md", bad_errors[0])

    def test_skill_frontmatter_and_openai_metadata_enforce_alignment(self):
        self.write_valid_skill("demo-skill")
        errors: list[str] = []
        validate_skill_frontmatter(self.root, errors)
        validate_skill_metadata(self.root, errors)
        self.assertEqual([], errors)

        self.write(
            ".agents/skills/wrong-folder/SKILL.md",
            "---\nname: other-name\ndescription: Mismatched.\n---\n",
        )
        frontmatter_errors: list[str] = []
        validate_skill_frontmatter(self.root, frontmatter_errors)
        self.assertTrue(any("does not match directory name" in error for error in frontmatter_errors))

        metadata_errors: list[str] = []
        validate_skill_metadata(self.root, metadata_errors)
        self.assertTrue(any("missing skill metadata" in error for error in metadata_errors))

        self.write(
            ".agents/skills/demo-skill/agents/openai.yaml",
            (
                "interface:\n"
                '  display_name: ""\n'
                '  short_description: "Run demo"\n'
                '  default_prompt: "Use $demo-skill-extra to run."\n'
                "policy:\n"
                "  allow_implicit_invocation: maybe\n"
            ),
        )
        bad_metadata: list[str] = []
        validate_skill_metadata(self.root, bad_metadata)
        self.assertTrue(any("interface.display_name" in error for error in bad_metadata))
        self.assertTrue(any("must reference $demo-skill" in error for error in bad_metadata))
        self.assertTrue(any("allow_implicit_invocation" in error for error in bad_metadata))

    def test_portable_paths_rejects_user_homes_and_allows_urls_and_local_overrides(self):
        self.write(
            "AGENTS.md",
            "API endpoint: /users/123 and https://api.github.com/users/azurras and https://example.com/home/docs\n",
        )
        self.write("spokes.json", '{"spokes": [], "projects": []}\n')
        self.write("spokes.local.json", '{"site": "C:/Users/alice/dev/site"}\n')
        self.write(".agents/lib/helper.py", 'URL = "https://github.com/users/azurras"\n')

        valid_errors: list[str] = []
        validate_portable_paths(self.root, valid_errors)
        self.assertEqual([], valid_errors)

        self.write("AGENTS.md", "Local root: C:\\Users\\alice\\dev\\builder\n")
        self.write("spokes.json", '{"url":"https://example.com/home","path":"/Users/alice/dev/site"}\n')
        self.write(".agents/skills/demo-skill/SKILL.md", "Check /home/alice/project\n")
        self.write(".agents/lib/helper.py", 'LOCAL = r"D:\\Users\\bob\\repo"\n')

        errors: list[str] = []
        validate_portable_paths(self.root, errors)
        self.assertEqual(4, len(errors))
        self.assertTrue(any("AGENTS.md:1:" in error for error in errors))
        self.assertTrue(any("spokes.json:1:" in error for error in errors))
        self.assertTrue(any("SKILL.md:1:" in error for error in errors))
        self.assertTrue(any("helper.py:1:" in error for error in errors))
        for error in errors:
            self.assertIn("spokes.local.json", error)


if __name__ == "__main__":
    unittest.main()
