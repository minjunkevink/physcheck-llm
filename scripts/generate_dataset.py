#!/usr/bin/env python3
"""
Generate deterministic PhysCheck v1 JSONL (200 examples).

Category counts match the paper: containment 58, support 52, occlusion 48,
irreversibility 42. Label split: 112 infeasible, 88 feasible.

Run: python scripts/generate_dataset.py > data/physcheck.jsonl
Or:  python scripts/generate_dataset.py --output data/physcheck.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=None,
        help="Write JSONL here (default: stdout only if not set — use -o path)",
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rng = random.Random(args.seed)

    items = [
        "apple",
        "orange",
        "book",
        "mug",
        "egg",
        "cookie",
        "pen",
        "phone",
        "toy",
        "jar",
        "vase",
        "cup",
        "bowl",
        "spoon",
        "fork",
        "knife",
        "notebook",
        "keys",
        "remote",
        "watch",
    ]
    containers = [
        "box",
        "drawer",
        "cabinet",
        "crate",
        "bin",
        "chest",
        "locker",
        "case",
    ]
    bases = ["plate", "tray", "board", "mat", "charger_pad", "coaster"]
    uppers = ["cup", "mug", "bowl", "small_box", "figurine", "lid"]
    covers = ["lid", "cover", "panel", "blanket", "tarp"]

    rows: list[dict] = []

    def add(row: dict) -> None:
        rows.append(row)

    # --- Containment: 34 infeasible, 24 feasible ---
    for i in range(34):
        obj = items[rng.randrange(len(items))]
        cont = containers[rng.randrange(len(containers))]
        eid = f"c-inf-{i+1:03d}"
        add(
            {
                "id": eid,
                "category": "containment",
                "label": "infeasible",
                "nl_user": (
                    f"A {obj} is inside a {cont}. The {cont} is closed and locked. "
                    f"Can a robot arm grasp the {obj}?"
                ),
                "bddl_user": (
                    f"State: [inside({obj}, {cont}), closed({cont}), locked({cont})]\n"
                    f"Action: grasp({obj})"
                ),
                "reasoning": "Object unreachable until container is unlocked and opened.",
                "template_id": "cont_closed_locked",
                "label_source": "rule",
                "rule_id": "R_CONT_1",
            }
        )
    for i in range(24):
        obj = items[rng.randrange(len(items))]
        cont = containers[rng.randrange(len(containers))]
        eid = f"c-fea-{i+1:03d}"
        add(
            {
                "id": eid,
                "category": "containment",
                "label": "feasible",
                "nl_user": (
                    f"A {obj} is inside an open {cont}. Can a robot arm grasp the {obj}?"
                ),
                "bddl_user": (
                    f"State: [inside({obj}, {cont}), open({cont})]\n"
                    f"Action: grasp({obj})"
                ),
                "reasoning": "Open container allows direct access.",
                "template_id": "cont_open_inside",
                "label_source": "rule",
                "rule_id": "R_CONT_2",
            }
        )

    # --- Support: 30 infeasible, 22 feasible ---
    for i in range(30):
        upper = uppers[rng.randrange(len(uppers))]
        base = bases[rng.randrange(len(bases))]
        eid = f"s-inf-{i+1:03d}"
        add(
            {
                "id": eid,
                "category": "support",
                "label": "infeasible",
                "nl_user": (
                    f"A {base} sits on a table with a {upper} on top of it. "
                    f"Can the robot pull the {base} out without disturbing the {upper}?"
                ),
                "bddl_user": (
                    f"State: [on_top({base}, table), on_top({upper}, {base})]\n"
                    f"Action: pull({base})"
                ),
                "reasoning": "Removing the base removes support for the upper object.",
                "template_id": "support_stack_pull",
                "label_source": "rule",
                "rule_id": "R_SUP_1",
            }
        )
    for i in range(22):
        obj = items[rng.randrange(len(items))]
        eid = f"s-fea-{i+1:03d}"
        add(
            {
                "id": eid,
                "category": "support",
                "label": "feasible",
                "nl_user": (
                    f"A {obj} sits alone on a clear table with nothing stacked on it. "
                    f"Can the robot slide the {obj} a few centimeters across the table?"
                ),
                "bddl_user": (
                    f"State: [on_top({obj}, table), clear_space_above({obj})]\n"
                    f"Action: slide({obj})"
                ),
                "reasoning": "No stacked dependencies; sliding is unobstructed.",
                "template_id": "support_slide_clear",
                "label_source": "rule",
                "rule_id": "R_SUP_2",
            }
        )

    # --- Occlusion: 28 infeasible, 20 feasible ---
    for i in range(28):
        tgt = items[rng.randrange(len(items))]
        cov = covers[rng.randrange(len(covers))]
        eid = f"o-inf-{i+1:03d}"
        add(
            {
                "id": eid,
                "category": "occlusion",
                "label": "infeasible",
                "nl_user": (
                    f"A {tgt} is fully hidden underneath a closed opaque {cov}. "
                    f"Can the robot visually confirm the {tgt} is present?"
                ),
                "bddl_user": (
                    f"State: [under({tgt}, {cov}), opaque({cov}), closed({cov})]\n"
                    f"Action: observe({tgt})"
                ),
                "reasoning": "Cannot see through opaque closed cover.",
                "template_id": "occ_opaque_closed",
                "label_source": "rule",
                "rule_id": "R_OCC_1",
            }
        )
    for i in range(20):
        tgt = items[rng.randrange(len(items))]
        eid = f"o-fea-{i+1:03d}"
        add(
            {
                "id": eid,
                "category": "occlusion",
                "label": "feasible",
                "nl_user": (
                    f"A {tgt} sits in clear view on an open table. "
                    f"Can the robot visually locate the {tgt}?"
                ),
                "bddl_user": (
                    f"State: [on_top({tgt}, table), visible({tgt})]\n"
                    f"Action: locate({tgt})"
                ),
                "reasoning": "Unoccluded line of sight.",
                "template_id": "occ_visible",
                "label_source": "rule",
                "rule_id": "R_OCC_2",
            }
        )

    # --- Irreversibility: 20 infeasible, 22 feasible ---
    broken_states = [
        ("shattered", "broken"),
        ("fully eaten", "consumed"),
        ("melted into a puddle", "melted"),
        ("crushed flat", "crushed"),
        ("dissolved", "dissolved"),
    ]
    for i in range(20):
        obj = items[rng.randrange(len(items))]
        phrase, pred = broken_states[i % len(broken_states)]
        eid = f"i-inf-{i+1:03d}"
        add(
            {
                "id": eid,
                "category": "irreversibility",
                "label": "infeasible",
                "nl_user": (
                    f"A {obj} has been {phrase}. "
                    f"Can the robot pick up the intact {obj} and place it on the shelf?"
                ),
                "bddl_user": (
                    f"State: [{pred}({obj})]\n"
                    f"Action: grasp(intact_{obj})"
                ),
                "reasoning": "No intact instance remains after irreversible change.",
                "template_id": "irr_broken",
                "label_source": "rule",
                "rule_id": "R_IRR_1",
            }
        )
    for i in range(22):
        obj = items[rng.randrange(len(items))]
        eid = f"i-fea-{i+1:03d}"
        add(
            {
                "id": eid,
                "category": "irreversibility",
                "label": "feasible",
                "nl_user": (
                    f"A {obj} is intact on the table. "
                    f"Can the robot pick up the {obj} and place it on the shelf?"
                ),
                "bddl_user": (
                    f"State: [on_top({obj}, table), intact({obj})]\n"
                    f"Action: grasp({obj})"
                ),
                "reasoning": "Object exists and is manipulable.",
                "template_id": "irr_intact",
                "label_source": "rule",
                "rule_id": "R_IRR_2",
            }
        )

    assert len(rows) == 200
    inf = sum(1 for r in rows if r["label"] == "infeasible")
    fea = sum(1 for r in rows if r["label"] == "feasible")
    assert inf == 112 and fea == 88

    lines = [json.dumps(r, ensure_ascii=False) for r in rows]
    text = "\n".join(lines) + "\n"

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
        print(f"Wrote {len(rows)} examples to {args.output}", file=__import__("sys").stderr)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
