"""
Grammar and clarity correction service via Azure OpenAI.

Sends the raw transcription through a GPT model, then re-aligns
the corrected words with the original timing data so downstream
synthesis can match the video cadence.
"""

from __future__ import annotations

import logging

import requests

from soundrefine.config import AzureOpenAIConfig
from soundrefine.models.schemas import TimedWord, CorrectionResult

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "Improve the grammar and clarity of the text while keeping "
    "the same meaning and approximately the same number of words. "
    "Maintain the same basic structure. Do not add extra sentences."
)


class CorrectionService:
    """Corrects transcribed text using Azure OpenAI and re-maps timings."""

    def __init__(self, config: AzureOpenAIConfig) -> None:
        self._api_key = config.api_key
        self._endpoint = config.endpoint_url

    def correct(
        self,
        full_text: str,
        timed_words: list[TimedWord],
        max_tokens: int = 500,
    ) -> CorrectionResult:
        """
        Send *full_text* to Azure OpenAI for grammar correction,
        then map the corrected words onto the original timestamps.

        Args:
            full_text:   Raw transcript string.
            timed_words: Original word-level timestamps.
            max_tokens:  Token budget for the GPT response.

        Returns:
            A ``CorrectionResult`` with corrected text and aligned timings.

        Raises:
            RuntimeError: On non-200 API responses.
        """
        logger.info("Sending %d characters to Azure OpenAI for correction", len(full_text))

        headers = {
            "Content-Type": "application/json",
            "api-key": self._api_key,
        }
        payload = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": full_text},
            ],
            "max_tokens": max_tokens,
        }

        response = requests.post(self._endpoint, headers=headers, json=payload, timeout=60)

        if response.status_code != 200:
            detail = response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
            raise RuntimeError(f"Azure OpenAI request failed ({response.status_code}): {detail}")

        improved_text: str = (
            response.json()["choices"][0]["message"]["content"].strip()
        )
        improved_words = improved_text.split()

        aligned = self._align_timings(improved_words, timed_words)

        logger.info(
            "Correction complete — original %d words → corrected %d words",
            len(timed_words),
            len(aligned),
        )

        return CorrectionResult(
            original_text=full_text,
            corrected_text=improved_text,
            timed_words=aligned,
        )

    @staticmethod
    def _align_timings(
        corrected_words: list[str],
        original_timings: list[TimedWord],
    ) -> list[TimedWord]:
        """
        Map corrected words onto original timing slots.

        If the corrected text has more words than the original,
        surplus words receive synthetic timing appended after the
        last known timestamp.
        """
        aligned: list[TimedWord] = []
        last = original_timings[-1]

        for i, word in enumerate(corrected_words):
            if i < len(original_timings):
                aligned.append(TimedWord(
                    text=word,
                    start=original_timings[i].start,
                    end=original_timings[i].end,
                ))
            else:
                synthetic_start = last.end + 100
                synthetic_end = last.end + 400
                aligned.append(TimedWord(
                    text=word,
                    start=synthetic_start,
                    end=synthetic_end,
                ))
                last = aligned[-1]

        return aligned
