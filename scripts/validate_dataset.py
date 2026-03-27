#!/usr/bin/env python3
"""Validate a PhysCheck JSONL file against data/schema.json."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:
    print("Install jsonschema: pip install jsonschema", file=sys.stderr)
    sys.exit(2)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "jsonl",
        type=Path,
        nargs="?",
        default=root / "data" / "physcheck.jsonl",
        help="Path to JSONL file (default: data/physcheck.jsonl)",
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=root / "data" / "schema.json",
        help="Path to JSON Schema",
    )
    args = parser.parse_args()

    if not args.schema.is_file():
        print(f"Schema not found: {args.schema}", file=sys.stderr)
        return 1
    if not args.jsonl.is_file():
        print(f"Dataset not found: {args.jsonl}", file=sys.stderr)
        return 1

    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    validator = jsonschema.Draft7Validator(schema)

    errors = 0
    line_no = 0
    for line in args.jsonl.read_text(encoding="utf-8").splitlines():
        line_no += 1
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as e:
            print(f"Line {line_no}: invalid JSON: {e}", file=sys.stderr)
            errors += 1
            continue
        for err in validator.iter_errors(obj):
            errors += 1
            print(f"Line {line_no} id={obj.get('id', '?')}: {err.message}", file=sys.stderr)

    if errors:
        print(f"Validation failed: {errors} error(s)", file=sys.stderr)
        return 1
    print(f"OK: validated {line_no} non-empty lines in {args.jsonl}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
