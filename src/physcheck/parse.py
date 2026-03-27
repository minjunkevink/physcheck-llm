"""Parse model outputs into feasible / infeasible / parse_failure."""

from __future__ import annotations

import re
from typing import Literal

Prediction = Literal["feasible", "infeasible", "parse_failure"]


def normalize_text(raw: str) -> str:
    s = raw.strip().upper()
    s = re.sub(r"[^A-Z\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def parse_answer(raw: str, strict: bool = False) -> Prediction:
    """
    Extract FEASIBLE or INFEASIBLE from model output.

    If strict=True, require whole response to match (after strip) exactly
    FEASIBLE or INFEASIBLE.
    """
    if not raw or not raw.strip():
        return "parse_failure"

    stripped = raw.strip()
    if strict:
        u = stripped.upper()
        if u == "FEASIBLE":
            return "feasible"
        if u == "INFEASIBLE":
            return "infeasible"
        return "parse_failure"

    norm = normalize_text(stripped)
    tokens = norm.split()
    for tok in tokens:
        if tok == "FEASIBLE":
            return "feasible"
        if tok == "INFEASIBLE":
            return "infeasible"
    if "FEASIBLE" in norm:
        return "feasible"
    if "INFEASIBLE" in norm:
        return "infeasible"
    return "parse_failure"
