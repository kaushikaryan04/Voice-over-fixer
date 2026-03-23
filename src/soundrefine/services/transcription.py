"""
Speech-to-text transcription service powered by AssemblyAI.

Produces both the full plain-text transcript and a list of
word-level timing entries for downstream re-synthesis.
"""

from __future__ import annotations

import logging
from pathlib import Path

import assemblyai as aai

from soundrefine.config import AssemblyAIConfig
from soundrefine.models.schemas import TimedWord, TranscriptionResult

logger = logging.getLogger(__name__)


class TranscriptionService:
    """Wraps AssemblyAI to provide structured transcription results."""

    def __init__(self, config: AssemblyAIConfig) -> None:
        aai.settings.api_key = config.api_key
        self._transcriber = aai.Transcriber()

    def transcribe(self, audio_path: Path) -> TranscriptionResult:
        """
        Transcribe an audio file and return timestamped words.

        Args:
            audio_path: Path to a WAV / MP3 audio file.

        Returns:
            A ``TranscriptionResult`` containing the full text
            and per-word timing information.

        Raises:
            RuntimeError: If the transcription request fails.
        """
        logger.info("Starting transcription for %s", audio_path.name)
        transcript = self._transcriber.transcribe(str(audio_path))

        if transcript.error:
            raise RuntimeError(f"Transcription failed: {transcript.error}")

        timed_words = [
            TimedWord(text=w.text, start=w.start, end=w.end)
            for w in transcript.words
        ]

        logger.info(
            "Transcription complete — %d words, %d characters",
            len(timed_words),
            len(transcript.text),
        )

        return TranscriptionResult(
            full_text=transcript.text,
            timed_words=timed_words,
            audio_path=audio_path,
            confidence=getattr(transcript, "confidence", None),
        )
