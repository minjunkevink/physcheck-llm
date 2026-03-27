"""Model adapters for PhysCheck evaluation."""

from physcheck.models.base import ModelAdapter
from physcheck.models.mock import MockAdapter
from physcheck.models.openai import OpenAIAdapter

__all__ = ["ModelAdapter", "MockAdapter", "OpenAIAdapter"]
