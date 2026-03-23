"""
End-to-end orchestration of the SoundRefine enhancement pipeline.

Coordinates the four service stages in order:
    Video → Transcription → Correction → Synthesis → Video (merge)
"""

from __future__ import annotations

import logging
from pathlib import Path

from soundrefine.config import AppConfig
from soundrefine.models.schemas import PipelineResult
from soundrefine.services.video import VideoService
from soundrefine.services.transcription import TranscriptionService
from soundrefine.services.correction import CorrectionService
from soundrefine.services.synthesis import SynthesisService

logger = logging.getLogger(__name__)


class Pipeline:
    """
    High-level orchestrator that runs the full audio-enhancement
    workflow and returns a ``PipelineResult``.
    """

    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._video_svc = VideoService()
        self._transcription_svc = TranscriptionService(config.assemblyai)
        self._correction_svc = CorrectionService(config.azure_openai)
        self._synthesis_svc = SynthesisService(config.polly)

    def run(
        self,
        video_path: Path,
        *,
        voice_id: str | None = None,
        on_progress: callable | None = None,
    ) -> PipelineResult:
        """
        Execute the full pipeline on *video_path*.

        Args:
            video_path: Path to the uploaded video file.
            voice_id:   Optional Polly voice override.
            on_progress: Optional callback ``(stage: str, detail: str) -> None``
                         invoked at each stage transition.

        Returns:
            A ``PipelineResult`` summarizing every output path and text.
        """

        def _progress(stage: str, detail: str = "") -> None:
            logger.info("[%s] %s", stage, detail)
            if on_progress:
                on_progress(stage, detail)

        steps: list[str] = []

        _progress("extract", f"Extracting audio from {video_path.name}")
        audio_path = self._video_svc.extract_audio(
            video_path, self._config.paths.extracted_audio,
        )
        steps.append("audio_extraction")

        _progress("transcribe", "Transcribing audio with AssemblyAI")
        transcription = self._transcription_svc.transcribe(audio_path)
        steps.append("transcription")

        _progress("correct", "Correcting transcription with Azure OpenAI")
        correction = self._correction_svc.correct(
            transcription.full_text,
            transcription.timed_words,
        )
        steps.append("grammar_correction")

        _progress("synthesize", "Generating enhanced audio with Amazon Polly")
        new_audio = self._synthesis_svc.synthesize(
            correction.timed_words,
            self._config.paths.processed_audio,
            video_path.stem,
            voice_id=voice_id,
        )
        steps.append("speech_synthesis")

        _progress("merge", "Merging enhanced audio with original video")
        output_video = self._video_svc.merge_audio_video(
            video_path, new_audio, self._config.paths.output,
        )
        steps.append("video_merge")

        _progress("done", f"Pipeline complete → {output_video.name}")

        return PipelineResult(
            input_video_path=video_path,
            extracted_audio_path=audio_path,
            processed_audio_path=new_audio,
            output_video_path=output_video,
            original_text=transcription.full_text,
            corrected_text=correction.corrected_text,
            processing_steps=steps,
        )
