"""Shared pytest fixtures for SoundRefine tests."""

from __future__ import annotations

import pytest
from pathlib import Path

from soundrefine.config import AppConfig, Paths
from soundrefine.models.schemas import TimedWord


@pytest.fixture
def tmp_paths(tmp_path: Path) -> Paths:
    """Create a Paths config pointing at temporary directories."""
    paths = Paths(
        uploads=tmp_path / "uploads",
        extracted_audio=tmp_path / "extracted_audio",
        processed_audio=tmp_path / "processed_audio",
        output=tmp_path / "output",
    )
    paths.ensure_all()
    return paths


@pytest.fixture
def sample_timed_words() -> list[TimedWord]:
    """A small set of timed words for unit testing."""
    return [
        TimedWord(text="Hello", start=0, end=500),
        TimedWord(text="world", start=600, end=1000),
        TimedWord(text="this", start=1100, end=1400),
        TimedWord(text="is", start=1500, end=1650),
        TimedWord(text="a", start=1700, end=1800),
        TimedWord(text="test", start=1900, end=2300),
    ]


@pytest.fixture
def app_config(tmp_paths: Paths) -> AppConfig:
    """AppConfig wired to temporary directories (API keys left empty)."""
    return AppConfig(paths=tmp_paths)
