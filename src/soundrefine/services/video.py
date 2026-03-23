"""
Video I/O service — audio extraction and final audio/video merging.

Uses MoviePy for both reading video tracks and writing the
enhanced output file.
"""

from __future__ import annotations

import logging
from pathlib import Path

from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.editor import VideoFileClip

logger = logging.getLogger(__name__)


class VideoService:
    """Handles video ↔ audio extraction and recombination."""

    @staticmethod
    def extract_audio(video_path: Path, output_dir: Path) -> Path:
        """
        Extract the audio track from a video file as WAV.

        Args:
            video_path: Path to the source video.
            output_dir: Directory where the extracted WAV is saved.

        Returns:
            Path to the extracted audio file.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        audio_out = output_dir / f"{video_path.stem}.wav"

        logger.info("Extracting audio from %s → %s", video_path.name, audio_out)
        video = VideoFileClip(str(video_path))
        try:
            video.audio.write_audiofile(str(audio_out), logger=None)
        finally:
            video.close()

        return audio_out

    @staticmethod
    def merge_audio_video(
        video_path: Path,
        audio_path: Path,
        output_dir: Path,
    ) -> Path:
        """
        Replace the audio track of a video with a new audio file.

        Args:
            video_path: Original video file.
            audio_path: Replacement audio file.
            output_dir: Directory for the final output.

        Returns:
            Path to the combined output video.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / video_path.name

        logger.info("Merging %s + %s → %s", video_path.name, audio_path.name, output_path)
        video = VideoFileClip(str(video_path))
        audio = AudioFileClip(str(audio_path))
        try:
            combined = video.set_audio(audio)
            combined.write_videofile(
                str(output_path),
                codec="libx264",
                audio_codec="aac",
                logger=None,
            )
        finally:
            video.close()
            audio.close()

        logger.info("Output video saved: %s", output_path)
        return output_path
