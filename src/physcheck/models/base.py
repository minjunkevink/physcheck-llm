"""Abstract model adapter."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Completion:
    text: str
    raw: dict | None = None


class ModelAdapter(ABC):
    name: str

    @abstractmethod
    def complete(self, system: str, user: str) -> Completion:
        raise NotImplementedError
