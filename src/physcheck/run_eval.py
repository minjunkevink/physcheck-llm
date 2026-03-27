#!/usr/bin/env python3
"""Run PhysCheck evaluation: dataset -> models -> parse -> metrics."""
from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from pathlib import Path

# package import when run as module; support python src/physcheck/run_eval.py
if __name__ == "__main__" and not __package__:
    _root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(_root / "src"))

from physcheck.baselines import baseline_always_feasible, baseline_random
from physcheck.config import RunConfig, build_adapter
from physcheck.dataset import Example, load_jsonl
from physcheck.metrics import accumulate
from physcheck.parse import parse_answer
from physcheck.prompts import SYSTEM_PROMPT, user_message


def cache_path(cache_dir: Path, model_safe: str, example_id: str) -> Path:
    return cache_dir / model_safe / f"{example_id}.json"


def load_cache(p: Path) -> str | None:
    if not p.is_file():
        return None
    data = json.loads(p.read_text(encoding="utf-8"))
    return data.get("text")


def save_cache(p: Path, text: str, meta: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {"text": text, **meta}
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=root / "config.yaml",
        help="Path to config YAML",
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=None,
        help="Override dataset path (else use config)",
    )
    parser.add_argument("--limit", type=int, default=None, help="Max examples to evaluate")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Load config and dataset, print counts, exit without API calls",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Write aggregate results JSON (default: runs/<run_id>/results.json)",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=None,
        help="Per-example cache directory (default: under runs/<run_id>)",
    )
    parser.add_argument(
        "--run-id",
        type=str,
        default=None,
        help="Run id for output paths (default: uuid)",
    )
    parser.add_argument(
        "--strict-parse",
        action="store_true",
        help="Require exact FEASIBLE/INFEASIBLE response",
    )
    args = parser.parse_args()

    cfg_path = args.config
    if not cfg_path.is_file():
        print(f"Config not found: {cfg_path}", file=sys.stderr)
        return 1

    cfg = RunConfig.from_yaml(cfg_path, root=root)
    ds_path = args.dataset or cfg.dataset_path
    if not ds_path.is_file():
        print(f"Dataset not found: {ds_path}", file=sys.stderr)
        return 1

    examples = load_jsonl(ds_path)
    if args.limit is not None:
        examples = examples[: args.limit]

    print(f"Dataset: {ds_path} ({len(examples)} examples)")
    print(f"Prompt format: {cfg.prompt_format}")
    print(f"Models configured: {len(cfg.models)}")

    if args.dry_run:
        print("Dry run OK — no API calls made.")
        return 0

    run_id = args.run_id or str(uuid.uuid4())[:8]
    runs_dir = root / "runs" / run_id
    cache_root = args.cache_dir or (runs_dir / "cache")
    out_path = args.output or (runs_dir / "results.json")

    results: dict = {
        "run_id": run_id,
        "dataset": str(ds_path),
        "n_examples": len(examples),
        "prompt_format": cfg.prompt_format,
        "models": {},
        "baselines": {},
    }

    # Baselines (deterministic)
    r_preds = baseline_random(examples, cfg.seed, cfg.baseline_p_feasible)
    f_preds = baseline_always_feasible(examples)
    results["baselines"]["random"] = accumulate(
        list(zip(examples, r_preds, strict=True))
    ).to_dict()
    results["baselines"]["always_feasible"] = accumulate(
        list(zip(examples, f_preds, strict=True))
    ).to_dict()

    for spec in cfg.models:
        adapter = build_adapter(spec)
        model_key = adapter.name.replace("/", "_").replace(":", "_")
        pairs: list[tuple[Example, object]] = []
        t0 = time.perf_counter()

        for ex in examples:
            cp = cache_path(cache_root, model_key, ex.id)
            text = load_cache(cp)
            meta: dict = {"example_id": ex.id, "model": adapter.name}
            if text is None:
                user = user_message(ex, cfg.prompt_format)
                try:
                    comp = adapter.complete(SYSTEM_PROMPT, user)
                    text = comp.text
                    meta["raw"] = comp.raw
                except Exception as e:
                    text = f"ERROR: {e}"
                    meta["error"] = str(e)
                save_cache(cp, text, meta)
            pred = parse_answer(text, strict=args.strict_parse)
            pairs.append((ex, pred))

        elapsed = time.perf_counter() - t0
        fm = accumulate(pairs)
        results["models"][model_key] = {
            "adapter": adapter.name,
            "spec": spec,
            "seconds": round(elapsed, 3),
            "metrics": fm.to_dict(),
            "predictions": [
                {
                    "id": ex.id,
                    "gold": ex.label,
                    "pred": pred,
                    "category": ex.category,
                }
                for ex, pred in pairs
            ],
        }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
