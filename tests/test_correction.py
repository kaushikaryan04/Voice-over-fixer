"""Tests for the CorrectionService timing-alignment logic."""

from soundrefine.models.schemas import TimedWord
from soundrefine.services.correction import CorrectionService


class TestAlignTimings:
    """Unit tests for the static _align_timings method (no API calls)."""

    def test_same_length(self, sample_timed_words):
        corrected = ["Hi", "earth", "this", "is", "a", "test"]
        aligned = CorrectionService._align_timings(corrected, sample_timed_words)

        assert len(aligned) == len(sample_timed_words)
        assert aligned[0].text == "Hi"
        assert aligned[0].start == sample_timed_words[0].start

    def test_fewer_corrected_words(self, sample_timed_words):
        corrected = ["Hello", "world"]
        aligned = CorrectionService._align_timings(corrected, sample_timed_words)

        assert len(aligned) == 2
        assert aligned[1].end == sample_timed_words[1].end

    def test_more_corrected_words(self, sample_timed_words):
        corrected = [w.text for w in sample_timed_words] + ["extra", "words"]
        aligned = CorrectionService._align_timings(corrected, sample_timed_words)

        assert len(aligned) == len(sample_timed_words) + 2
        surplus = aligned[-1]
        assert surplus.text == "words"
        assert surplus.start > sample_timed_words[-1].end
