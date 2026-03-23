"""
Typed data structures for the audio processing pipeline.

Using dataclasses for clarity, immutability, and IDE support
instead of raw dictionaries.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class TimedWord:
    """A single word with its timestamp boundaries (in milliseconds)."""

    text: str
    start: int
    end: int

    @property
    def duration_ms(self) -> int:
        return self.end - self.start


@dataclass
class TranscriptionResult:
    """Output of the speech-to-text transcription stage."""

    full_text: str
    timed_words: list[TimedWord]
    audio_path: Path
    confidence: float | None = None


@dataclass
class CorrectionResult:
    """Output of the AI grammar-correction stage."""

    original_text: str
    corrected_text: str
    timed_words: list[TimedWord]


@dataclass
class PipelineResult:
    """Final result after the full enhancement pipeline completes."""

    input_video_path: Path
    extracted_audio_path: Path
    processed_audio_path: Path
    output_video_path: Path
    original_text: str
    corrected_text: str
    processing_steps: list[str] = field(default_factory=list)
