"""Load and validate PhysCheck JSONL examples."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Literal

Category = Literal["containment", "support", "occlusion", "irreversibility"]
Label = Literal["feasible", "infeasible"]


@dataclass(frozen=True, slots=True)
class Example:
    id: str
    category: Category
    label: Label
    nl_user: str
    bddl_user: str
    reasoning: str | None = None
    template_id: str | None = None
    label_source: str | None = None
    rule_id: str | None = None

    @classmethod
    def from_dict(cls, d: dict) -> Example:
        return cls(
            id=d["id"],
            category=d["category"],
            label=d["label"],
            nl_user=d["nl_user"],
            bddl_user=d["bddl_user"],
            reasoning=d.get("reasoning"),
            template_id=d.get("template_id"),
            label_source=d.get("label_source"),
            rule_id=d.get("rule_id"),
        )


def load_jsonl(path: Path) -> list[Example]:
    import json

    out: list[Example] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        out.append(Example.from_dict(json.loads(line)))
    return out


def iter_jsonl(path: Path) -> Iterator[Example]:
    import json

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        yield Example.from_dict(json.loads(line))
