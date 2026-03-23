"""Tests for file handling utilities."""

from pathlib import Path

from soundrefine.utils.file_handler import sanitize_filename, extract_stem, cleanup_directory


class TestSanitizeFilename:
    def test_removes_special_chars(self):
        assert sanitize_filename("my<video>.mp4") == "myvideo.mp4"

    def test_collapses_whitespace(self):
        assert sanitize_filename("my   video   file.mp4") == "my_video_file.mp4"

    def test_preserves_valid_names(self):
        assert sanitize_filename("clean-name_v2.mp4") == "clean-name_v2.mp4"


class TestExtractStem:
    def test_from_string(self):
        assert extract_stem("path/to/video.mp4") == "video"

    def test_from_path(self):
        assert extract_stem(Path("/tmp/audio.wav")) == "audio"


class TestCleanupDirectory:
    def test_removes_files(self, tmp_path):
        (tmp_path / "a.txt").write_text("hello")
        (tmp_path / "b.txt").write_text("world")
        count = cleanup_directory(tmp_path)
        assert count == 2
        assert list(tmp_path.iterdir()) == []

    def test_nonexistent_dir(self, tmp_path):
        count = cleanup_directory(tmp_path / "nope")
        assert count == 0
