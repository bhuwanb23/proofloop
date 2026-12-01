"""Logging configuration."""

from __future__ import annotations

import logging
import os


def configure_logging() -> None:
    """Configure root logging once."""
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=level,
        format='{"level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}',
    )
