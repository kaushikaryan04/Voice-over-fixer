"""Tests for configuration loading and validation."""

from soundrefine.config import AppConfig, Paths, AssemblyAIConfig


class TestPaths:
    def test_ensure_all_creates_directories(self, tmp_paths):
        for attr in ("uploads", "extracted_audio", "processed_audio", "output"):
            assert getattr(tmp_paths, attr).is_dir()


class TestAppConfig:
    def test_validate_reports_missing_keys(self):
        config = AppConfig(
            assemblyai=AssemblyAIConfig(api_key=""),
        )
        issues = config.validate()
        assert any("ASSEMBLYAI_API_KEY" in i for i in issues)

    def test_validate_passes_with_keys(self):
        config = AppConfig(
            assemblyai=AssemblyAIConfig(api_key="key1"),
        )
        issues = config.validate()
        missing_assembly = [i for i in issues if "ASSEMBLYAI" in i]
        assert len(missing_assembly) == 0
