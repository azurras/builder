from pathlib import Path
import unittest

from spec_fixture import DEFAULT_MERMAID, reviewed_spec
from change_spec import (
    ARCHITECTURE_AND_DESIGN_SECTIONS,
    FIELDS,
    LEGACY_FIELDS,
    LEGACY_FORMAT_SPEC_NAMES,
    LEGACY_ROW_SPEC_NAMES,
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
                original_body = DEFAULT_MERMAID if section != "Design" else "Keep the footer legible."
                updated_body = (
                    "```mermaid\nflowchart LR\n    A[Old] --> B[New]\n```"
                    if section != "Design"
                    else "Updated Design details."
                )
                pending = valid.replace(f"## {section}\n{original_body}", f"## {section}\nPending.")
                self.assertTrue(validate_spec(pending))
                edited = valid.replace(f"## {section}\n{original_body}", f"## {section}\n{updated_body}")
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

    def test_gfm_tables_are_required_for_new_specs(self):
        valid = reviewed_spec("a" * 40)
        self.assertEqual(validate_spec(valid), [])
        bare_rows = valid.replace(
            "| ID | Requirement |\n| --- | --- |\n| R-1 | The footer is visible. |",
            "R-1 | The footer is visible.",
        )
        self.assertTrue(any("Markdown table" in err for err in validate_spec(bare_rows)))
        missing_sep = valid.replace("| --- | --- |\n", "")
        self.assertTrue(any("Markdown table" in err for err in validate_spec(missing_sep)))
        wrong_cols = valid.replace("| R-1 | The footer is visible. |", "| R-1 | The footer | extra |")
        self.assertTrue(any("populated table cells" in err for err in validate_spec(wrong_cols)))

    def test_ste_prose_enforces_sentence_length_and_banned_terms_outside_code(self):
        valid = reviewed_spec("a" * 40)
        self.assertEqual(validate_spec(valid), [])

        long_sentence = " ".join(["word"] * 26) + "."
        too_long = valid.replace("## Problem\nKeep the footer legible.", f"## Problem\n{long_sentence}")
        self.assertTrue(any("26 words" in err for err in validate_spec(too_long)))

        for banned in ("The system should work.", "We utilize caches.", "Check logs, etc."):
            with self.subTest(banned=banned):
                bad = valid.replace("## Problem\nKeep the footer legible.", f"## Problem\n{banned}")
                self.assertTrue(any("non-STE word" in err for err in validate_spec(bad)))

        code_exempt = valid.replace(
            "## Problem\nKeep the footer legible.",
            "## Problem\nSee `should utilize etc.` and https://example.com/should/utilize/etc.\n"
            "```text\nThis fenced block should utilize several words " + " ".join(["token"] * 30) + ".\n```",
        )
        old_review = "\n".join(valid.split("## Review\n")[1].splitlines()[:2])
        code_exempt = code_exempt.replace(
            old_review,
            f"- **Reviewer:** `independent`\n- **Fingerprint:** `{contract_id(code_exempt)}`",
        )
        self.assertEqual(validate_spec(code_exempt), [])

    def test_mermaid_diagrams_and_labeled_metadata_are_required_for_new_specs(self):
        valid = reviewed_spec("a" * 40, mode="native | Docs only.")
        self.assertEqual(validate_spec(valid), [])

        ascii_arch = valid.replace(f"## Current Architecture\n{DEFAULT_MERMAID}", "## Current Architecture\n```\nA -> B\n```")
        self.assertTrue(any("mermaid" in err for err in validate_spec(ascii_arch)))

        bad_header = valid.replace("flowchart TD", "gantt")
        self.assertTrue(any("supported diagram type" in err for err in validate_spec(bad_header)))

        raw_proof = valid.replace("- **Mode:** `native`\n- **Reason:** Docs only.", "native | Docs only.")
        self.assertTrue(any("Proof Mode" in err for err in validate_spec(raw_proof)))

        old_review = "\n".join(valid.split("## Review\n")[1].splitlines()[:2])
        raw_review = valid.replace(old_review, f"independent | {contract_id(valid)}")
        self.assertTrue(any("Review" in err for err in validate_spec(raw_review)))

        self.assertIn("2026-12-20-13-45-builder-spec-tables-and-ste-checks.md", LEGACY_FORMAT_SPEC_NAMES)

    def test_legacy_row_allowlist_covers_only_completed_legacy_specs(self):
        legacy_row_name = "2026-12-20-13-22-builder-phase1-mechanical-guardrails.md"
        self.assertIn(legacy_row_name, LEGACY_ROW_SPEC_NAMES)
        legacy_path = Path("docs/specs") / legacy_row_name
        fields = dict.fromkeys(FIELDS, "The system should utilize legacy prose.")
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
        raw = "# Legacy row spec\n" + "".join(f"\n## {key}\n{value}\n" for key, value in fields.items())
        legacy_spec = raw.replace("FINGERPRINT", contract_id(raw, legacy_path))
        self.assertEqual(validate_spec(legacy_spec, legacy_path), [])
        self.assertTrue(validate_spec(legacy_spec, Path("docs/specs/2026-12-20-13-45-builder-new.md")))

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
