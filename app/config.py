from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:

    data_directory: Path = Path("samples")
    max_file_bytes: int = 1_048_576
    snippet_characters: int = 200

    @classmethod
    def from_environment(cls) -> Settings:
        return cls(
            data_directory=Path(os.getenv("DATA_DIR", "samples")),
            max_file_bytes=int(
                os.getenv("MAX_FILE_BYTES", str(1_048_576))
            ),
            snippet_characters=int(
                os.getenv("SNIPPET_CHARS", "200")
            ),
        )
