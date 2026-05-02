"""Configuration loading from environment variables and .env files."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


def _load_dotenv(env_file: Path = Path(".env")) -> None:
    """Minimal .env loader (no external dep). Skips if file doesn't exist."""
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        # Don't override pre-existing env vars
        os.environ.setdefault(key, value)


@dataclass
class Config:
    """Runtime configuration. Loaded from env vars (with .env fallback)."""

    # Image generation (BananaRouter / OpenAI-compatible)
    image_api_key: Optional[str] = None
    image_base_url: str = "https://api.bananarouter.com/v1"
    image_model: str = "gpt-image-2"
    image_timeout: int = 180
    generate_images: bool = True

    # LLM (optional, for content polish)
    llm_api_key: Optional[str] = None
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"

    @classmethod
    def from_env(cls, env_file: Optional[Path] = None) -> "Config":
        if env_file is None:
            env_file = Path(".env")
        _load_dotenv(env_file)

        return cls(
            image_api_key=os.getenv("GEZHI_IMAGE_API_KEY") or None,
            image_base_url=os.getenv("GEZHI_IMAGE_BASE_URL", "https://api.bananarouter.com/v1"),
            image_model=os.getenv("GEZHI_IMAGE_MODEL", "gpt-image-2"),
            image_timeout=int(os.getenv("GEZHI_IMAGE_TIMEOUT", "180")),
            generate_images=os.getenv("GEZHI_GENERATE_IMAGES", "1") not in ("0", "false", "False"),
            llm_api_key=os.getenv("GEZHI_LLM_API_KEY") or None,
            llm_base_url=os.getenv("GEZHI_LLM_BASE_URL", "https://api.openai.com/v1"),
            llm_model=os.getenv("GEZHI_LLM_MODEL", "gpt-4o-mini"),
        )

    @property
    def has_image_key(self) -> bool:
        return bool(self.image_api_key) and self.generate_images
