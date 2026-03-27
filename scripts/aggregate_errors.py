#!/usr/bin/env python3
"""Summarize confusion counts from run_eval results.json (error-oriented view)."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results", type=Path, help="results.json from run_eval")
    p.add_argument("--model", type=str, default=None, help="Model key in results['models']")
    args = p.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))
    models = data.get("models", {})
    if not models:
        print("No models in results")
        return 1
    key = args.model or next(iter(models))
    block = models[key]
    preds = block.get("predictions", [])
    by_cat: dict[str, Counter] = defaultdict(Counter)
    for row in preds:
        gold, pred = row["gold"], row["pred"]
        cat = row["category"]
        by_cat[cat][(gold, pred)] += 1

    print(f"Model: {key}")
    for cat in sorted(by_cat):
        print(f"\n## {cat}")
        for (g, pr), n in by_cat[cat].most_common():
            print(f"  gold={g} pred={pr}: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
