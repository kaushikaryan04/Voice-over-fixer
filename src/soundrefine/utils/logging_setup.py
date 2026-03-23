"""
Application-wide logging configuration.

Call ``configure_logging()`` once at startup to set up
structured log output for every module in the package.
"""

from __future__ import annotations

import logging
import sys


def configure_logging(level: int = logging.INFO) -> None:
    """Set up root-level logging with a consistent format."""
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root = logging.getLogger("soundrefine")
    root.setLevel(level)
    root.addHandler(handler)
    root.propagate = False
