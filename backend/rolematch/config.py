import os
import sys
from pathlib import Path

from pydantic import BaseModel, ConfigDict, field_validator

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    data_dir: Path

    @field_validator("data_dir")
    @classmethod
    def private(cls, path: Path) -> Path:
        if not path.is_absolute() or path.resolve().is_relative_to(ROOT):
            raise ValueError("Use an absolute directory outside the repository")
        return path.resolve()

    @classmethod
    def load(cls):
        base = Path.home() / (
            "Library/Application Support"
            if sys.platform == "darwin"
            else ".local/share"
        )
        if sys.platform != "darwin":
            base = Path(os.getenv("XDG_DATA_HOME") or base)
        return cls(data_dir=os.getenv("ROLEMATCH_DATA_DIR") or base / "RoleMatch")
