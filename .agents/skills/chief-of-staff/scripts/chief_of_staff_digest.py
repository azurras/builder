#!/usr/bin/env python3
"""Generate a read-only Chief of Staff digest of Builder specs, spokes, and active worktrees."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from chief_of_staff import build_digest_data, render_digest_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Builder repository root")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON instead of Markdown")
    args = parser.parse_args(argv)
    try:
        data = build_digest_data(args.root)
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 1
    if args.as_json:
        print(json.dumps(data, indent=2, sort_keys=True))
    else:
        print(render_digest_markdown(data), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
