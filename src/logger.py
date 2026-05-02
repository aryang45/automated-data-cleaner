"""Centralized logging configuration.

Why this file is `logger.py` (not `logging.py`): Python ships a standard-library
module named `logging`. Naming our file `logging.py` would shadow it, so every
`import logging` would pick up our module instead of the real one. The bug is
silent and painful, so we use `logger.py` instead.

Usage from anywhere in the project:

    from src.logger import get_logger

    log = get_logger(__name__)
    log.info("Loaded %d rows", n)
    log.debug("intermediate state: %r", obj)

Logs go to two places:

- **Console (stderr)** at INFO and above (so you see what the app is doing).
- **`logs/app.log`** at DEBUG and above (rotating, ~2 MB x 5 files).
"""

from __future__ import annotations

import logging
import logging.handlers
import sys
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_FILE = LOG_DIR / "app.log"

LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)-22s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

ROOT_NAME = "autoclean"


def _ensure_configured() -> logging.Logger:
    """Configure the root project logger exactly once, return it."""
    root = logging.getLogger(ROOT_NAME)
    if getattr(root, "_configured", False):
        return root

    root.setLevel(logging.DEBUG)
    root.propagate = False

    LOG_DIR.mkdir(exist_ok=True)

    formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)

    console = logging.StreamHandler(sys.stderr)
    console.setLevel(logging.INFO)
    console.setFormatter(formatter)
    root.addHandler(console)

    file_handler = logging.handlers.RotatingFileHandler(
        LOG_FILE,
        maxBytes=2_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    root._configured = True  # type: ignore[attr-defined]
    root.info("Logging initialised: console=INFO, file=DEBUG -> %s", LOG_FILE)
    return root


def get_logger(name: str) -> logging.Logger:
    """Return a child logger under the project's namespace."""
    _ensure_configured()
    short = name.replace("src.", "").replace("__main__", "main")
    return logging.getLogger(f"{ROOT_NAME}.{short}")


def log_shape_change(log: logging.Logger, op: str, before, after, **extra) -> None:
    """Helper used by cleaners to emit a uniform 'shape changed' log line."""
    parts = [f"op={op}", f"shape {before} -> {after}"]
    for k, v in extra.items():
        parts.append(f"{k}={v}")
    log.info(" | ".join(parts))
