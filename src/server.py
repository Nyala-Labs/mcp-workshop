"""
MCP server: exposes a single tool to read files under a configurable allow-listed directory.

Run (from repository root, with dependencies installed):

    python -m src.server

Claude Desktop and the MCP Inspector launch this process and speak JSON-RPC over stdio.
See `curriculum.md` and `README.md` for the full workshop flow.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from src.logger import logger

# FastMCP instance name appears in client UIs; keep it stable for workshop screenshots.
server = FastMCP("workshop-file-server")


def get_allowed_root() -> Path:
    """
    Load ALLOWED_DATA_DIR from the environment (see `.env.example`).

    Resolving to an absolute path avoids ambiguity when the host process sets a
    different working directory than you expect.
    """
    load_dotenv()
    raw = os.environ.get("ALLOWED_DATA_DIR", "./safe_data")
    return Path(raw).expanduser().resolve()


def secure_read_text(file_path: str, *, allowed_root: Path | None = None) -> str:
    """
    Read a UTF-8 text file strictly under `allowed_root`.

    Raises:
        ValueError: If the path is absolute, empty, or escapes the allowed directory
            (path traversal / ``..`` segments).
        FileNotFoundError: If the path does not exist or is not a file.
        OSError: For unexpected filesystem errors (permissions, etc.).

    This function is the security gate for the MCP tool; unit tests target it directly.
    """
    root = (allowed_root or get_allowed_root()).resolve()
    if not file_path or not file_path.strip():
        raise ValueError("file_path must be non-empty")

    user_path = Path(file_path)
    if user_path.is_absolute():
        raise ValueError("Absolute paths are not allowed; use a path relative to the safe directory")

    # Join then resolve so .. and symlinks are normalized before the containment check.
    candidate = (root / user_path).resolve()

    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError("Path escapes the allowed directory") from exc

    if not candidate.is_file():
        raise FileNotFoundError(str(candidate))

    logger.info("secure_read_text: reading %s", candidate)
    return candidate.read_text(encoding="utf-8")


@server.tool()
def read_secure_file(file_path: str) -> str:
    """
    Read a UTF-8 text file from the workshop safe data directory.

    Args:
        file_path: Relative path inside the allow-listed directory (for example
            ``notes/hello.txt``). Absolute paths are rejected.
    """
    return secure_read_text(file_path)


if __name__ == "__main__":
    # stdio transport: JSON-RPC on stdin/stdout. Do not write to stdout for logging.
    logger.info("Starting MCP server (stdio transport); allowed root: %s", get_allowed_root())
    server.run(transport="stdio")
