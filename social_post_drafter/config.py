"""Configuration loading for the social post drafter."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 500
DEFAULT_LOG_PATH = Path.home() / ".local" / "share" / "social-post-drafter" / "posts.csv"

CONFIG_ENV = "SOCIAL_POST_DRAFT_CONFIG"


@dataclass
class Config:
    endpoint: str = DEFAULT_ENDPOINT
    model: str = DEFAULT_MODEL
    temperature: float = DEFAULT_TEMPERATURE
    max_tokens: int = DEFAULT_MAX_TOKENS
    log_path: Path = DEFAULT_LOG_PATH

    @classmethod
    def load(cls) -> "Config":
        """Load configuration from a TOML file, overridden by environment."""
        config_path = os.environ.get(CONFIG_ENV)
        data: dict = {}
        if config_path:
            path = Path(config_path)
            if path.exists():
                with path.open("rb") as handle:
                    data = tomllib.load(handle)
        else:
            default_config = (
                Path.home() / ".config" / "social-post-drafter" / "config.toml"
            )
            if default_config.exists():
                with default_config.open("rb") as handle:
                    data = tomllib.load(handle)

        section = data.get("drafter", {})
        return cls(
            endpoint=section.get(
                "endpoint", os.environ.get("SOCIAL_POST_DRAFT_ENDPOINT", DEFAULT_ENDPOINT)
            ),
            model=section.get(
                "model", os.environ.get("SOCIAL_POST_DRAFT_MODEL", DEFAULT_MODEL)
            ),
            temperature=float(section.get("temperature", DEFAULT_TEMPERATURE)),
            max_tokens=int(section.get("max_tokens", DEFAULT_MAX_TOKENS)),
            log_path=Path(section.get("log_path", DEFAULT_LOG_PATH)),
        )
