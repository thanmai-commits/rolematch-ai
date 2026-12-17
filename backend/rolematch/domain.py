from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Evidence:
    identifier: str
    text: str


class Encoder(Protocol):
    def encode(self, text: str) -> tuple[float, ...]: ...


class SuggestionProvider(Protocol):
    def suggest(
        self, requirement: str, evidence: tuple[Evidence, ...]
    ) -> tuple[str, ...]:
        """Return proposed evidence IDs for validation."""
        ...
