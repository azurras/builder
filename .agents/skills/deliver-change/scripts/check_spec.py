"""Validate a change specification and print its review fingerprint."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from artifact_quality import markdown_sections
from change_spec import contract_id, spec_metadata, validate_spec
from spoke_registry import require_active_project


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--previous", type=Path, help="Compare against the prior reviewed agreement")
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    try:
        text = args.spec.read_text(encoding="utf-8")
        problems = validate_spec(text, args.spec)
        if problems:
            raise ValueError("\n".join(problems))
        meta = spec_metadata(text, args.spec)
        require_active_project(args.root, meta["Project"])
        if args.previous:
            previous = args.previous.read_text(encoding="utf-8")
            if validate_spec(previous, args.previous) or spec_metadata(previous, args.previous)["Status"] == "draft":
                raise ValueError("Supply a valid reviewed baseline")
            before = contract_id(previous, args.previous)
            if before != contract_id(text, args.spec) and before not in meta["Notes"]:
                raise ValueError("Record the previous fingerprint, authority, reason and impact. Repeat review.")
        print(f'{meta["Status"]} | {contract_id(text, args.spec)}')
        return 0
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
