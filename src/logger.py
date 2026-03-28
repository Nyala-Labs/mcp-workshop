"""
Logging configuration for MCP servers (stdio transport).

THE STDIO RULE (critical):
  Standard output (stdout) is reserved for MCP JSON-RPC messages. If you write
  debug text, tracebacks, or even accidental `print()` output to stdout, you
  will corrupt the protocol stream and hosts (Claude Desktop, Inspector) will
  behave unpredictably.

INDUSTRY PRACTICE:
  - Send application logs to stderr via logging.StreamHandler(sys.stderr), OR
  - Log to rotating files under a known directory.

This module configures Python's `logging` package so all log records go to
stderr by default. The MCP server process should never call `print()` for
operational messages; use `logger.info(...)`, `logger.error(...)`, etc.
"""

from __future__ import annotations

import logging
import sys
from typing import Final

_DEFAULT_NAME: Final = "mcp_workshop"


def configure_logging(name: str = _DEFAULT_NAME, level: int = logging.INFO) -> logging.Logger:
    """
    Return a logger that writes ONLY to stderr (never stdout).

    Idempotent: if handlers already exist on this logger, we do not add duplicates.
    """
    log = logging.getLogger(name)
    if log.handlers:
        log.setLevel(level)
        return log

    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(level)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    log.setLevel(level)
    log.addHandler(handler)
    # Avoid double-printing if root logger also has handlers in some environments
    log.propagate = False
    return log


# Module-level logger for `from src.logger import logger` convenience
logger = configure_logging()
