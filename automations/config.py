"""Environment-backed configuration with no embedded credentials."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_MODEL = "claude-opus-5-5"


def default_state_dir() -> Path:
    return Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local" / "state") / "personal-agent-asset"


@dataclass(frozen=True)
class Config:
    provider: str = "anthropic"
    model: str = DEFAULT_MODEL
    state_dir: Path = field(default_factory=default_state_dir)
    dry_run: bool = False
    locale: str = "en"
    arxiv_query: str | None = None

    @classmethod
    def from_env(cls, dry_run: bool = False, locale: str | None = None) -> "Config":
        return cls(
            provider=os.getenv("AGENT_PROVIDER", "anthropic"),
            model=os.getenv("ANTHROPIC_MODEL", DEFAULT_MODEL),
            state_dir=Path(os.getenv("AUTOMATION_STATE_DIR") or default_state_dir()).expanduser(),
            dry_run=dry_run,
            locale=locale or os.getenv("AGENT_LOCALE", "en"),
            arxiv_query=os.getenv("ARXIV_SEARCH_QUERY") or None,
        )
