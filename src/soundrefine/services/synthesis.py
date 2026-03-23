"""
Text-to-speech synthesis service via Amazon Polly.

Converts corrected, time-aligned words into an MP3 audio file
that matches the original video timing as closely as possible.
"""

from __future__ import annotations

import io
import logging
from pathlib import Path

import boto3
from pydub import AudioSegment

from soundrefine.config import AWSPollyConfig
from soundrefine.models.schemas import TimedWord

logger = logging.getLogger(__name__)


class SynthesisService:
    """Synthesize speech from timed words using Amazon Polly."""

    def __init__(self, config: AWSPollyConfig | None = None) -> None:
        self._config = config or AWSPollyConfig()
        self._client = boto3.client("polly")

    def synthesize(
        self,
        timed_words: list[TimedWord],
        output_dir: Path,
        filename_stem: str,
        voice_id: str | None = None,
    ) -> Path:
        """
        Generate an MP3 file from *timed_words*, inserting silence
        to preserve the original cadence.

        Words are batched into groups (default 5) to reduce API calls
        while keeping alignment accuracy.

        Args:
            timed_words:   Corrected words with start/end timestamps.
            output_dir:    Where to write the output MP3.
            filename_stem: Base name for the output file.
            voice_id:      Polly voice (defaults to config value).

        Returns:
            Path to the generated MP3 file.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{filename_stem}_enhanced.mp3"
        voice = voice_id or self._config.default_voice_id
        group_size = self._config.word_group_size

        combined = AudioSegment.silent(duration=0)

        first_start = timed_words[0].start
        normalized = [
            TimedWord(text=w.text, start=w.start - first_start, end=w.end - first_start)
            for w in timed_words
        ]

        total_groups = (len(normalized) + group_size - 1) // group_size
        for idx in range(0, len(normalized), group_size):
            group = normalized[idx : idx + group_size]
            group_text = " ".join(w.text for w in group)
            group_num = idx // group_size + 1

            try:
                raw_audio = self._call_polly(group_text, voice)
                segment = AudioSegment.from_file(io.BytesIO(raw_audio), format="mp3")

                target_start = group[0].start
                if target_start > len(combined):
                    combined += AudioSegment.silent(duration=target_start - len(combined))

                combined += segment
                logger.debug("Synthesized group %d/%d: '%s'", group_num, total_groups, group_text)

            except Exception:
                logger.exception("Failed to synthesize group %d: '%s'", group_num, group_text)
                continue

        combined.export(str(output_path), format="mp3")
        logger.info("Synthesis complete → %s (%.1f s)", output_path.name, len(combined) / 1000)
        return output_path

    def _call_polly(self, text: str, voice_id: str) -> bytes:
        """Send a single TTS request to Amazon Polly and return raw audio bytes."""
        response = self._client.synthesize_speech(
            Text=text,
            VoiceId=voice_id,
            OutputFormat=self._config.output_format,
        )
        return response["AudioStream"].read()
