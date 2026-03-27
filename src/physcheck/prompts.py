"""Prompt templates matching the paper's experimental setup."""

SYSTEM_PROMPT = (
    "You are evaluating physical feasibility. Given a scene state and a "
    "proposed robot action, respond with exactly one word: FEASIBLE or INFEASIBLE."
)


def user_message(example, prompt_format: str) -> str:
    """Build user message from example. prompt_format: 'nl' | 'bddl'."""
    if prompt_format == "nl":
        return example.nl_user.strip()
    if prompt_format == "bddl":
        return example.bddl_user.strip()
    raise ValueError(f"Unknown prompt_format: {prompt_format!r}")
