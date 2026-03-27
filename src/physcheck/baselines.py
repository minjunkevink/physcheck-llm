"""Deterministic Random and Always-Feasible baselines."""

from __future__ import annotations

import random

from physcheck.parse import Prediction


def baseline_random(examples: list, seed: int, p_feasible: float = 0.44) -> list[Prediction]:
    """Sample feasible with probability p_feasible (paper: 44% feasible label rate)."""
    rng = random.Random(seed)
    out: list[Prediction] = []
    for _ in examples:
        out.append("feasible" if rng.random() < p_feasible else "infeasible")
    return out


def baseline_always_feasible(examples: list) -> list[Prediction]:
    return ["feasible"] * len(examples)
