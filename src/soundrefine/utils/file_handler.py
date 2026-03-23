"""
File and path management utilities.

Handles temporary file storage, safe filename generation,
and cleanup of intermediate pipeline artifacts.
"""

from __future__ import annotations

import logging
import re
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)


def sanitize_filename(name: str) -> str:
    """Strip unsafe characters and collapse whitespace in a filename."""
    name = re.sub(r'[^\w\s\-.]', '', name)
    name = re.sub(r'\s+', '_', name.strip())
    return name


def extract_stem(file_path: str | Path) -> str:
    """Return the filename stem (no extension, no directory)."""
    return Path(file_path).stem


def save_uploaded_file(uploaded_file, destination_dir: Path) -> Path:
    """
    Persist a Streamlit UploadedFile to *destination_dir*.

    Returns the resolved path of the saved file.
    """
    destination_dir.mkdir(parents=True, exist_ok=True)
    safe_name = sanitize_filename(uploaded_file.name)
    dest = destination_dir / safe_name
    dest.write_bytes(uploaded_file.read())
    logger.info("Saved upload to %s (%d bytes)", dest, dest.stat().st_size)
    return dest


def cleanup_directory(directory: Path, *, keep_dir: bool = True) -> int:
    """
    Remove all files inside *directory*.

    Returns the count of deleted files.  If *keep_dir* is ``False``,
    the directory itself is also removed.
    """
    if not directory.exists():
        return 0
    count = 0
    for item in directory.iterdir():
        if item.is_file():
            item.unlink()
            count += 1
        elif item.is_dir():
            shutil.rmtree(item)
            count += 1
    if not keep_dir:
        directory.rmdir()
    logger.info("Cleaned %d item(s) from %s", count, directory)
    return count
