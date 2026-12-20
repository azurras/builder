from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/skills/publish-builder-changes/scripts"))
from validate_hub_state import validate_skill_imports


class SkillImportTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.write("skills/reports/scripts/record_run.py", "raise RuntimeError('never execute this')")
        self.write("lib/runtime_evidence.py", "")

    def write(self, name, source):
        path = self.root / ".agents" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")

    def errors(self):
        errors = []
        validate_skill_imports(self.root, errors)
        return errors

    def test_cross_skill_and_reverse_library_imports_report_the_source_and_fix(self):
        self.write("skills/verify/scripts/replay.py", "def replay():\n    from record_run import append_case")
        self.write("lib/check.py", "import os, record_run as recorder")
        errors = self.errors()
        self.assertEqual(2, len(errors))
        self.assertTrue(any("replay.py:2" in error for error in errors))
        self.assertTrue(any("check.py:1" in error for error in errors))
        for error in errors:
            self.assertIn(".agents/lib", error)
            self.assertIn("record_run", error)

    def test_same_skill_helpers_shared_modules_and_tests_are_allowed(self):
        self.write("skills/reports/scripts/list.py", "import record_run\nfrom runtime_evidence import masked")
        self.write("skills/verify/tests/test_cli.py", "import record_run")
        self.write("lib/check.py", "import runtime_evidence\nmessage = 'import record_run'")
        self.assertEqual([], self.errors())

    def test_invalid_syntax_cannot_skip_inspection(self):
        self.write("lib/broken.py", "import")
        self.assertIn("broken.py:1", self.errors()[0])
