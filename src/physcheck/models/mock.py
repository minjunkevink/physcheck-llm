"""Deterministic mock for CI and dry runs."""

from __future__ import annotations

from physcheck.models.base import Completion, ModelAdapter


class MockAdapter(ModelAdapter):
    """Returns a fixed answer or alternates for testing."""

    def __init__(self, name: str = "mock", response: str = "FEASIBLE") -> None:
        self.name = name
        self._response = response

    def complete(self, system: str, user: str) -> Completion:
        return Completion(text=self._response, raw={"mock": True})
