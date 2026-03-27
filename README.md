# PhysCheck (physcheck-llm)

Runnable benchmark pipeline for **PhysCheck**: text-only physical feasibility questions for language models, as described in the project paper (see branch `paper` for `paper.tex` / PDF).

## Dataset version

Canonical data: **`data/physcheck.jsonl`** (200 examples).  
Version metadata: **`data/DATASET_VERSION`**.  
Regenerate (deterministic, seed 42):

```bash
python scripts/generate_dataset.py --output data/physcheck.jsonl
python scripts/validate_dataset.py data/physcheck.jsonl
```

Frozen predicate vocabulary for symbolic strings: **`data/predicates.yaml`** (v1 list; BEHAVIOR-1K mining is optional future work).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

## Evaluate (midterm scope: natural language)

1. **Dry run** (no API calls; validates config + dataset load):

   ```bash
   PYTHONPATH=src python -m physcheck.run_eval --dry-run
   ```

2. **Mock model** (CI default; no keys):

   ```bash
   PYTHONPATH=src python -m physcheck.run_eval --output runs/local/results.json
   ```

3. **OpenAI** (set `OPENAI_API_KEY`; uncomment model in `config.yaml`):

   ```bash
   export OPENAI_API_KEY=sk-...
   # In config.yaml add:
   #   - type: openai
   #     model: gpt-4o
   PYTHONPATH=src python -m physcheck.run_eval --output runs/gpt4o/results.json
   ```

Options:

- `--dataset PATH` — override JSONL (e.g. `data/fixtures/sample.jsonl` for smoke tests).
- `--limit N` — evaluate first N examples.
- `--prompt-format` is controlled by `config.yaml` (`nl` or `bddl`).
- `--cache-dir` / `--run-id` — control caching under `runs/<id>/cache/`.
- `--strict-parse` — require exact `FEASIBLE` / `INFEASIBLE` answer.

## Outputs and paper alignment

- **Per-run JSON**: `results.json` with per-model metrics (accuracy, sycophancy rate on infeasible gold), baselines (Random, Always-Feasible), and per-example predictions.
- **CSV summary** (for tables / spreadsheets):

  ```bash
  python scripts/export_results.py runs/local/results.json --csv runs/local/summary.csv
  ```

- **LaTeX placeholder rows** (BDDL column still `---` until you run symbolic eval):

  ```bash
  python scripts/export_results.py runs/local/results.json --latex runs/local/table_rows.tex
  ```

- **Confusion-style summary**:

  ```bash
  python scripts/aggregate_errors.py runs/local/results.json
  ```

## CI (GitHub Actions)

On **`main`**, `.github/workflows/ci.yml` runs: `ruff`, JSON Schema validation of `data/physcheck.jsonl`, `pytest`, dry-run, and a short mock eval on `data/fixtures/sample.jsonl`. No API secrets required.

## Reproducibility checklist

1. Note git commit SHA when reporting numbers.
2. Record **`data/DATASET_VERSION`** and `config.yaml` (`seed`, `prompt_format`, model IDs).
3. Keep `runs/<id>/results.json` (and caches if you need to audit raw completions).

## Layout

| Path | Purpose |
|------|---------|
| `data/schema.json` | JSON Schema for each JSONL line |
| `data/physcheck.jsonl` | Full benchmark |
| `data/fixtures/sample.jsonl` | Small fixture for tests / smoke |
| `config.yaml` | Dataset path, models, seed |
| `src/physcheck/` | Loader, prompts, parse, metrics, adapters, CLI |
| `scripts/validate_dataset.py` | Schema validation |
| `scripts/generate_dataset.py` | Regenerate 200-example JSONL |
| `scripts/export_results.py` | CSV / LaTeX export |
| `scripts/aggregate_errors.py` | Error summaries |

## Paper branch

LaTeX write-up and PDF live on branch **`paper`**. Implementation and CI target **`main`**.
