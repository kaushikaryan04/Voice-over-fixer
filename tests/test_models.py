"""Tests for data model schemas."""

from soundrefine.models.schemas import TimedWord, TranscriptionResult, PipelineResult
from pathlib import Path


class TestTimedWord:
    def test_duration(self):
        word = TimedWord(text="hello", start=100, end=500)
        assert word.duration_ms == 400

    def test_immutability(self):
        word = TimedWord(text="test", start=0, end=100)
        try:
            word.text = "changed"
            assert False, "Should have raised FrozenInstanceError"
        except AttributeError:
            pass


class TestTranscriptionResult:
    def test_creation(self, sample_timed_words):
        result = TranscriptionResult(
            full_text="Hello world this is a test",
            timed_words=sample_timed_words,
            audio_path=Path("/tmp/test.wav"),
        )
        assert len(result.timed_words) == 6
        assert result.confidence is None


class TestPipelineResult:
    def test_processing_steps_default(self):
        result = PipelineResult(
            input_video_path=Path("/tmp/in.mp4"),
            extracted_audio_path=Path("/tmp/audio.wav"),
            processed_audio_path=Path("/tmp/out.mp3"),
            output_video_path=Path("/tmp/out.mp4"),
            original_text="original",
            corrected_text="corrected",
        )
        assert result.processing_steps == []
