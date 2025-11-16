from __future__ import annotations

import logging
from typing import Optional

from .config import Settings


_LOGGING_CONFIGURED = False


def setup_logging(settings: Settings) -> None:
    """Configure root logging once, respecting existing handlers."""
    global _LOGGING_CONFIGURED

    if _LOGGING_CONFIGURED:
        return

    root_logger = logging.getLogger()
    if root_logger.handlers:
        # Assume hosting environment configured logging already.
        _LOGGING_CONFIGURED = True
        return

    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    log_format = (
        '{"time":"%(asctime)s","level":"%(levelname)s","name":"%(name)s","message":"%(message)s"}'
        if settings.log_format.lower() == "json"
        else "%(asctime)s %(levelname)s [%(name)s] %(message)s"
    )

    logging.basicConfig(level=log_level, format=log_format)
    _LOGGING_CONFIGURED = True
