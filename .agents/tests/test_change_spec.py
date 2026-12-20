from pathlib import Path
import unittest

from spec_fixture import DEFAULT_MERMAID, reviewed_spec
from change_spec import (
    FIELDS,
    LEGACY_FIELDS,
    LEGACY_SPEC_NAMES,
    LEGACY_V1_SPEC_NAMES,
    contract_id,
    spec_metadata,
    validate_spec,
)


class SpecTests(unittest.TestCase):
    def test_every_v2_section_and_header_bullet_is_required_and_unique(self):
        valid = reviewed_spec("a" * 40)
        self.assertEqual(validate_spec(valid), [])
        for name in FIELDS:
            with self.subTest(name=name):
                self.assertTrue(validate_spec(valid.replace(f"## {name}\n", "")))
                self.assertTrue(validate_spec(valid + f"\n## {name}\n- Duplicate.\n"))
        self.assertTrue(validate_spec(valid.replace("# Spec: Show footer", "# Show footer")))
        self.assertTrue(validate_spec(valid.replace("- **Source Repo:** `https://github.com/azurras/builder.git`\n", "")))

    def test_bullet_lists_tables_mermaid_impact_and_dod_are_enforced(self):
        valid = reviewed_spec("a" * 40, project="builder", mode="native | Docs only.")
        self.assertEqual(validate_spec(valid), [])

        paragraph_goals = valid.replace("- Keep the footer visible on every view.", "Keep the footer visible on every view.")
        self.assertTrue(any("Goals: format as a bullet list" in err for err in validate_spec(paragraph_goals)))

        no_problem_bullets = valid.replace("- The footer clips on mobile viewports.", "The footer clips on mobile viewports.")
        self.assertTrue(any("Problem / Motivation" in err for err in validate_spec(no_problem_bullets)))

        ascii_arch = valid.replace(DEFAULT_MERMAID, "```\nA -> B\n```", 1)
        self.assertTrue(any("mermaid" in err for err in validate_spec(ascii_arch)))

        no_impact = valid.replace("#### Impact\n- Footer stays readable on every viewport.", "")
        self.assertTrue(any("Impact" in err for err in validate_spec(no_impact)))

        unchecked_dod = valid.replace("- [x] Footer renders cleanly on every view.", "- [ ] Footer renders cleanly on every view.")
        self.assertTrue(any("Definition of Done" in err for err in validate_spec(unchecked_dod)))

        bare_req = valid.replace(
            "| ID | Requirement |\n| --- | --- |\n| R-1 | The footer is visible. |",
            "R-1 | The footer is visible.",
        )
        self.assertTrue(any("Markdown table" in err for err in validate_spec(bare_req)))

    def test_fingerprint_ignores_completion_progress_but_catches_contract_edits(self):
        valid = reviewed_spec("a" * 40, project="builder", mode="native | Docs only.")
        baseline_id = contract_id(valid)

        updated_progress = (
            valid.replace("- [x] Footer renders cleanly on every view.", "- [ ] Footer renders cleanly on every view.")
            .replace("| AC-1 | Inspect view 1. | PASS | Footer visible in view 1. |", "| AC-1 | Inspect view 1. | Pending | Pending. |")
            .replace("- **Status:** `complete`", "- **Status:** `reviewed`")
            .replace("- **Revision:** `" + "a" * 40 + "`", "- **Revision:** Pending.")
        )
        self.assertEqual(baseline_id, contract_id(updated_progress))
        self.assertEqual(validate_spec(updated_progress), [])

        contract_edit = valid.replace("The footer is visible.", "The footer is optional.")
        self.assertNotEqual(baseline_id, contract_id(contract_edit))
        self.assertTrue(validate_spec(contract_edit))

    def test_ste_prose_enforces_sentence_length_and_banned_terms_outside_code(self):
        valid = reviewed_spec("a" * 40)
        long_sentence = " ".join(["word"] * 26) + "."
        too_long = valid.replace("Keep the footer legible on narrow screens.", long_sentence)
        self.assertTrue(any("26 words" in err for err in validate_spec(too_long)))

        for banned in ("The system should work.", "We utilize caches.", "Check logs, etc."):
            with self.subTest(banned=banned):
                bad = valid.replace("Keep the footer legible on narrow screens.", banned)
                self.assertTrue(any("non-STE word" in err for err in validate_spec(bad)))

        code_exempt = valid.replace(
            "Keep the footer legible on narrow screens.",
            "See `should utilize etc.` and https://example.com/should/utilize/etc.",
        )
        code_exempt = code_exempt.replace(
            spec_metadata(valid)["Approval Fingerprint"],
            contract_id(code_exempt),
        )
        self.assertEqual(validate_spec(code_exempt), [])

    def test_closed_legacy_v1_allowlist_validates_only_completed_legacy_files(self):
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
        self.assertTrue(validate_spec(legacy_spec, Path("docs/specs/2026-12-20-14-08-builder-new.md")))
        self.assertEqual(6, len(LEGACY_V1_SPEC_NAMES))

    def test_completion_rejects_incomplete_or_fake_proof(self):
        valid = reviewed_spec("a" * 40, count=2)
        self.assertEqual(validate_spec(valid), [])
        for before, after in [
            ("AC-1 | R-1", "AC-1 | R-2"),
            ("| AC-1 | Inspect view 1. | PASS |", "| AC-1 | Inspect view 1. | FAIL |"),
            ("a" * 40, "abcdef0"),
            ("Footer visible in view 1.", "Pending."),
            ("- None.", "- Still open."),
        ]:
            with self.subTest(after=after):
                self.assertTrue(validate_spec(valid.replace(before, after)))


if __name__ == "__main__":
    unittest.main()
