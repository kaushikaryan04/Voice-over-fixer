"""
Service layer — each module encapsulates one stage of the
SoundRefine audio-enhancement pipeline.

Pipeline stages:
    1. video       — extract / merge audio ↔ video
    2. transcription — speech-to-text via AssemblyAI
    3. correction   — grammar correction via Azure OpenAI
    4. synthesis    — text-to-speech via Amazon Polly
"""

from soundrefine.services.video import VideoService
from soundrefine.services.transcription import TranscriptionService
from soundrefine.services.correction import CorrectionService
from soundrefine.services.synthesis import SynthesisService

__all__ = [
    "VideoService",
    "TranscriptionService",
    "CorrectionService",
    "SynthesisService",
]
