#!/usr/bin/env python3
"""Emit a read-only Builder delivery telemetry report in Markdown or JSON."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from delivery_telemetry import collect_telemetry, render_telemetry_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Builder repository root")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit structured JSON instead of Markdown")
    args = parser.parse_args(argv)
    try:
        metrics = collect_telemetry(args.root)
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 1
    if args.as_json:
        print(json.dumps(metrics, indent=2, sort_keys=True))
    else:
        print(render_telemetry_markdown(metrics), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
