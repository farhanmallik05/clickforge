"""Host-only runtime configuration for ClickForge."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_TARGET_REPO = "https://github.com/pallets/click.git"
DEFAULT_TARGET_REF = "8.5.1"
DEFAULT_TARGET_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
DEFAULT_MAX_RETRIES = 3
DEFAULT_MUTATION_FLOOR = 0.80


@dataclass(frozen=True)
class ClickForgeConfig:
    """Configuration loaded from host environment variables."""

    target_repo: str = DEFAULT_TARGET_REPO
    target_ref: str = DEFAULT_TARGET_REF
    target_commit: str = DEFAULT_TARGET_COMMIT
    max_retries: int = DEFAULT_MAX_RETRIES
    mutation_floor: float = DEFAULT_MUTATION_FLOOR
    output_dir: Path = Path("out")
    db_path: Path = Path(".clickforge/ledger.db")

    @classmethod
    def from_env(cls) -> ClickForgeConfig:
        """Build configuration from environment variables with safe defaults."""
        return cls(
            target_repo=os.getenv("CLICKFORGE_TARGET_REPO", DEFAULT_TARGET_REPO),
            target_ref=os.getenv("CLICKFORGE_TARGET_REF", DEFAULT_TARGET_REF),
            target_commit=os.getenv("CLICKFORGE_TARGET_COMMIT", DEFAULT_TARGET_COMMIT),
            max_retries=int(os.getenv("CLICKFORGE_MAX_RETRIES", str(DEFAULT_MAX_RETRIES))),
            mutation_floor=float(
                os.getenv("CLICKFORGE_MUTATION_FLOOR", str(DEFAULT_MUTATION_FLOOR))
            ),
            output_dir=Path(os.getenv("CLICKFORGE_OUTPUT_DIR", "out")),
            db_path=Path(os.getenv("CLICKFORGE_DB_PATH", ".clickforge/ledger.db")),
        )
