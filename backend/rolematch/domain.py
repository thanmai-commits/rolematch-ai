from typing import Protocol


class Encoder(Protocol):
    def encode(self, text: str) -> tuple[float, ...]: ...
