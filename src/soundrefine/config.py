"""
Centralized configuration management for SoundRefine.

Loads environment variables and exposes validated settings
used across the application pipeline.
"""

from __future__ import annotations

import os
import logging
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"


@dataclass(frozen=True)
class Paths:
    """Runtime directory paths for each pipeline stage."""

    uploads: Path = field(default_factory=lambda: DATA_DIR / "uploads")
    extracted_audio: Path = field(default_factory=lambda: DATA_DIR / "extracted_audio")
    processed_audio: Path = field(default_factory=lambda: DATA_DIR / "processed_audio")
    output: Path = field(default_factory=lambda: DATA_DIR / "output")

    def ensure_all(self) -> None:
        """Create every data directory if it doesn't already exist."""
        for directory in (self.uploads, self.extracted_audio, self.processed_audio, self.output):
            directory.mkdir(parents=True, exist_ok=True)
            logger.debug("Ensured directory: %s", directory)


@dataclass(frozen=True)
class AssemblyAIConfig:
    """AssemblyAI transcription service credentials."""

    api_key: str = field(default_factory=lambda: os.getenv("ASSEMBLYAI_API_KEY", ""))


@dataclass(frozen=True)
class AzureOpenAIConfig:
    """Azure OpenAI endpoint credentials for text correction."""

    api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    endpoint_url: str = field(default_factory=lambda: os.getenv("AZURE_ENDPOINT_URL", ""))


@dataclass(frozen=True)
class AWSPollyConfig:
    """Amazon Polly voice synthesis settings."""

    default_voice_id: str = "Joey"
    output_format: str = "mp3"
    word_group_size: int = 5


@dataclass(frozen=True)
class StreamlitConfig:
    """Streamlit UI behaviour settings."""

    max_upload_mb: int = 4
    allowed_extensions: tuple[str, ...] = ("mp4", "mov", "avi", "mkv")


@dataclass(frozen=True)
class AppConfig:
    """Top-level application configuration aggregator."""

    paths: Paths = field(default_factory=Paths)
    assemblyai: AssemblyAIConfig = field(default_factory=AssemblyAIConfig)
    azure_openai: AzureOpenAIConfig = field(default_factory=AzureOpenAIConfig)
    polly: AWSPollyConfig = field(default_factory=AWSPollyConfig)
    streamlit: StreamlitConfig = field(default_factory=StreamlitConfig)

    def validate(self) -> list[str]:
        """Return a list of missing-but-required config fields."""
        issues: list[str] = []
        if not self.assemblyai.api_key:
            issues.append("ASSEMBLYAI_API_KEY is not set")
        if not self.azure_openai.api_key:
            issues.append("OPENAI_API_KEY is not set")
        if not self.azure_openai.endpoint_url:
            issues.append("AZURE_ENDPOINT_URL is not set")
        return issues


def get_config() -> AppConfig:
    """Build and return the global application configuration."""
    config = AppConfig()
    config.paths.ensure_all()
    issues = config.validate()
    if issues:
        logger.warning("Configuration issues detected: %s", "; ".join(issues))
    return config
