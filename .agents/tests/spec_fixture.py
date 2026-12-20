"""One small reviewed contract for isolated Git fixtures."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from change_spec import FIELDS, contract_id


def reviewed_spec(candidate, *, project="site-dev", mode="runtime", count=1):
    fields = dict.fromkeys(FIELDS, "Keep the footer legible.")
    fields.update({
        "Project": project,
        "Status": "complete" if project == "builder" else "verified",
        "Review": "independent | FINGERPRINT",
        "Candidate": candidate,
        "Open Questions": "None.",
        "Requirements": "R-1 | The footer is visible.",
        "Acceptance Criteria": "\n".join(f"AC-{i} | R-1 | View {i} shows the footer." for i in range(1, count+1)),
        "Verification Strategy": "\n".join(f"AC-{i} | Inspect view {i}." for i in range(1, count+1)),
        "Completion Evidence": "\n".join(f"AC-{i} | PASS | Footer visible in view {i}." for i in range(1, count+1)),
        "Proof Mode": mode,
    })
    text = "# Show footer\n" + "".join(f"\n## {key}\n{value}\n" for key, value in fields.items())
    return text.replace("FINGERPRINT", contract_id(text))
