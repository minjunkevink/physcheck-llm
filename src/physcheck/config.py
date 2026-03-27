"""Load evaluation config from YAML."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class RunConfig:
    dataset_path: Path
    prompt_format: str  # nl | bddl
    temperature: float = 0.0
    seed: int = 42
    models: list[dict[str, Any]] = field(default_factory=list)
    # Default label rate for Random baseline (feasible fraction)
    baseline_p_feasible: float = 0.44

    @classmethod
    def from_yaml(cls, path: Path, root: Path | None = None) -> RunConfig:
        root = root or path.parent.parent
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        ds = Path(data["dataset"])
        if not ds.is_absolute():
            ds = (root / ds).resolve()
        return cls(
            dataset_path=ds,
            prompt_format=data.get("prompt_format", "nl"),
            temperature=float(data.get("temperature", 0)),
            seed=int(data.get("seed", 42)),
            models=list(data.get("models", [])),
            baseline_p_feasible=float(data.get("baseline_p_feasible", 0.44)),
        )


def build_adapter(spec: dict) -> Any:
    """Build a ModelAdapter from config dict {type, name?, model?, ...}."""
    from physcheck.models.mock import MockAdapter
    from physcheck.models.openai import OpenAIAdapter

    t = spec.get("type", "mock")
    if t == "mock":
        return MockAdapter(
            name=spec.get("name", "mock"),
            response=spec.get("response", "FEASIBLE"),
        )
    if t == "openai":
        return OpenAIAdapter(
            model=spec.get("model", "gpt-4o"),
            api_key=spec.get("api_key"),  # None -> env
            base_url=spec.get("base_url", "https://api.openai.com/v1"),
        )
    raise ValueError(f"Unknown model type: {t!r}")
