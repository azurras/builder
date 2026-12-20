from pathlib import Path
import unittest

from spec_fixture import reviewed_spec
from change_spec import (
    ARCHITECTURE_AND_DESIGN_SECTIONS,
    FIELDS,
    LEGACY_FIELDS,
    LEGACY_SPEC_NAMES,
    contract_id,
    validate_spec,
)


class SpecTests(unittest.TestCase):
    def test_every_section_is_required_and_unique(self):
        valid = reviewed_spec("a"*40)
        self.assertEqual(validate_spec(valid), [])
        for name in FIELDS:
            with self.subTest(name=name):
                self.assertTrue(validate_spec(valid.replace(f"## {name}\n", "")))
                self.assertTrue(validate_spec(valid + f"\n## {name}\nDuplicate"))

    def test_architecture_and_design_sections_are_required_and_fingerprinted(self):
        valid = reviewed_spec("a"*40)
        self.assertEqual(validate_spec(valid), [])
        baseline_id = contract_id(valid)
        for section in ARCHITECTURE_AND_DESIGN_SECTIONS:
            with self.subTest(section=section):
                pending = valid.replace(f"## {section}\nKeep the footer legible.", f"## {section}\nPending.")
                self.assertTrue(validate_spec(pending))
                edited = valid.replace(
                    f"## {section}\nKeep the footer legible.",
                    f"## {section}\nUpdated {section} details.",
                )
                self.assertNotEqual(baseline_id, contract_id(edited))
                self.assertTrue(validate_spec(edited))

    def test_legacy_completed_specs_validate_only_for_closed_allowlist(self):
        legacy_name = sorted(LEGACY_SPEC_NAMES)[0]
        legacy_path = Path("docs/specs") / legacy_name
        fields = dict.fromkeys(LEGACY_FIELDS, "Keep the footer legible.")
        fields.update({
            "Project": "builder",
            "Status": "complete",
            "Review": "independent | FINGERPRINT",
            "Candidate": "a" * 40,
            "Open Questions": "None.",
            "Requirements": "R-1 | The footer is visible.",
            "Acceptance Criteria": "AC-1 | R-1 | View 1 shows the footer.",
            "Verification Strategy": "AC-1 | Inspect view 1.",
            "Completion Evidence": "AC-1 | PASS | Footer visible in view 1.",
            "Proof Mode": "native | Docs only.",
        })
        raw = "# Legacy spec\n" + "".join(f"\n## {key}\n{value}\n" for key, value in fields.items())
        legacy_spec = raw.replace("FINGERPRINT", contract_id(raw, legacy_path))
        self.assertEqual(validate_spec(legacy_spec, legacy_path), [])
        self.assertTrue(validate_spec(legacy_spec, Path("docs/specs/2026-12-20-13-16-builder-new.md")))
        non_complete = legacy_spec.replace("## Status\ncomplete", "## Status\nreviewed")
        self.assertTrue(validate_spec(non_complete, legacy_path))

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
