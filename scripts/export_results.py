#!/usr/bin/env python3
"""Export results.json metrics to CSV (and optional LaTeX table rows)."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results", type=Path)
    p.add_argument("--csv", type=Path, default=None, help="Write summary CSV")
    p.add_argument("--latex", type=Path, default=None, help="Write LaTeX rows for syntax-gap table")
    args = p.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))

    rows = []
    for name, block in data.get("models", {}).items():
        m = block.get("metrics", {}).get("overall", {})
        rows.append(
            {
                "model": name,
                "n": m.get("n"),
                "accuracy": m.get("accuracy"),
                "sycophancy_rate": m.get("sycophancy_rate"),
                "parse_failures": m.get("parse_failures"),
            }
        )
    for name, block in data.get("baselines", {}).items():
        m = block.get("overall", block) if "overall" in block else block
        if isinstance(m, dict) and "n" in m:
            rows.append(
                {
                    "model": f"baseline:{name}",
                    "n": m.get("n"),
                    "accuracy": m.get("accuracy"),
                    "sycophancy_rate": m.get("sycophancy_rate"),
                    "parse_failures": m.get("parse_failures"),
                }
            )

    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
            if rows:
                w.writeheader()
                w.writerows(rows)
        print(f"Wrote {args.csv}")

    if args.latex:
        lines = []
        for r in rows:
            if r["model"].startswith("baseline:"):
                continue
            acc = r.get("accuracy")
            acc_s = f"{acc * 100:.1f}" if acc is not None else "---"
            lines.append(f"{r['model']} & {acc_s} & --- & --- \\\\")
        args.latex.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Wrote {args.latex}")

    if not args.csv and not args.latex:
        for r in rows:
            print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
