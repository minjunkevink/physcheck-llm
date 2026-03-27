"""Validate fixture and full dataset against JSON Schema."""
import json
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "data" / "schema.json").read_text(encoding="utf-8"))
VALIDATOR = jsonschema.Draft7Validator(SCHEMA)


def _validate_jsonl(path: Path) -> None:
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        errors = list(VALIDATOR.iter_errors(obj))
        assert not errors, f"line {i}: {errors[0].message}"


def test_sample_fixture():
    _validate_jsonl(ROOT / "data" / "fixtures" / "sample.jsonl")


def test_full_dataset():
    p = ROOT / "data" / "physcheck.jsonl"
    if not p.is_file():
        pytest.skip("data/physcheck.jsonl not generated yet")
    _validate_jsonl(p)
