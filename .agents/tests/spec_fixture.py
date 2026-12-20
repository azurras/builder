"""One small reviewed contract for isolated Git fixtures."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from change_spec import FIELDS, contract_id


def gfm_table(headers: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    header_line = "| " + " | ".join(headers) + " |"
    separator_line = "| " + " | ".join("---" for _ in headers) + " |"
    body_lines = ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join([header_line, separator_line, *body_lines])


def format_proof_mode(mode: str) -> str:
    if mode == "runtime":
        return "- **Mode:** `runtime`"
    if mode.startswith("native | "):
        return f"- **Mode:** `native`\n- **Reason:** {mode[9:]}"
    return mode


DEFAULT_MERMAID = "```mermaid\nflowchart TD\n    A[Start] --> B[End]\n```"


def reviewed_spec(candidate, *, project="site-dev", mode="runtime", count=1):
    fields = dict.fromkeys(FIELDS, "Keep the footer legible.")
    fields.update({
        "Project": project,
        "Status": "complete" if project == "builder" else "verified",
        "Current Architecture": DEFAULT_MERMAID,
        "Proposed Architecture": DEFAULT_MERMAID,
        "Review": "- **Reviewer:** `independent`\n- **Fingerprint:** `FINGERPRINT`",
        "Candidate": candidate,
        "Open Questions": "None.",
        "Requirements": gfm_table(("ID", "Requirement"), [("R-1", "The footer is visible.")]),
        "Acceptance Criteria": gfm_table(
            ("ID", "Requirement", "Acceptance Criterion"),
            [(f"AC-{i}", "R-1", f"View {i} shows the footer.") for i in range(1, count + 1)],
        ),
        "Verification Strategy": gfm_table(
            ("Criterion", "Verification Strategy"),
            [(f"AC-{i}", f"Inspect view {i}.") for i in range(1, count + 1)],
        ),
        "Completion Evidence": gfm_table(
            ("Criterion", "Status", "Observed Evidence"),
            [(f"AC-{i}", "PASS", f"Footer visible in view {i}.") for i in range(1, count + 1)],
        ),
        "Proof Mode": format_proof_mode(mode),
    })
    text = "# Show footer\n" + "".join(f"\n## {key}\n{value}\n" for key, value in fields.items())
    return text.replace("FINGERPRINT", contract_id(text))
