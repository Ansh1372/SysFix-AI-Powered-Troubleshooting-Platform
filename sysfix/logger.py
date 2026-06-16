"""
SysFix Logging

Configures structured logging to both console and file.
Every AI workflow logs: request, response, errors, execution time.
"""

import logging
import sys
from pathlib import Path
from sysfix.config import settings


def setup_logging() -> logging.Logger:
    """Configure and return the sysfix logger."""
    logger = logging.getLogger("sysfix")

    # Don't add handlers if already configured
    if logger.handlers:
        return logger

    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

    # --- Console Handler (minimal, user-friendly) ---
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(logging.WARNING)
    console_fmt = logging.Formatter("%(levelname)s: %(message)s")
    console_handler.setFormatter(console_fmt)

    # --- File Handler (detailed, for debugging) ---
    settings.ensure_dirs()
    log_file = settings.LOG_DIR / "sysfix.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s.%(funcName)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_fmt)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


# Module-level logger ready to import anywhere
logger = setup_logging()
