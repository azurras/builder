import unittest

from spec_fixture import reviewed_spec
from change_spec import FIELDS, validate_spec


class SpecTests(unittest.TestCase):
    def test_every_section_is_required_and_unique(self):
        valid = reviewed_spec("a"*40)
        self.assertEqual(validate_spec(valid), [])
        for name in FIELDS:
            with self.subTest(name=name):
                self.assertTrue(validate_spec(valid.replace(f"## {name}\n", "")))
                self.assertTrue(validate_spec(valid + f"\n## {name}\nDuplicate"))

    def test_completion_rejects_changed_contract_and_incomplete_or_fake_proof(self):
        valid = reviewed_spec("a"*40, count=2)
        self.assertEqual(validate_spec(valid), [])
        for before, after in [
            ("# Show footer", "# Show footer\nOmit a requirement."),
            ("footer is visible", "footer is optional"),
            ("AC-1 | R-1", "AC-1 | R-2"),
            ("AC-2 | Inspect", "AC-1 | Inspect"),
            ("AC-1 | PASS", "AC-1 | FAIL"),
            ("AC-2 | PASS", "AC-1 | PASS"),
            ("AC-2 | PASS", "AC-3 | PASS"),
            ("AC-2 | PASS", "~~~\nAC-2 | PASS"),
            ("a"*40, "abcdef0"),
            ("Footer visible in view 1.", "Pending."),
        ]:
            with self.subTest(after=after):
                self.assertTrue(validate_spec(valid.replace(before, after)))
