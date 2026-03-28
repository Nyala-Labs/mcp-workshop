# MCP Workshop — Secure file MCP server (Python)

Industry-style **120-minute** workshop: students build a **Python MCP server** that exposes a **secure file-reading tool**, test it with the **official MCP Inspector**, and connect it to **Claude Desktop**. Full minute-by-minute plan: [`curriculum.md`](curriculum.md).

## Prerequisites

- **Python 3.10+**
- **Node.js** (for `npx` and the Inspector)
- **Claude Desktop** (optional but recommended for the “real host” segment)

## Quick start

### 1. Install dependencies

Using **pip** (virtual environment recommended):

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Or install from `requirements.txt`:

```bash
pip install -r requirements.txt
```

Using **uv**:

```bash
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
```

### 2. Configure the allow-listed directory

```bash
cp .env.example .env
```

Edit `.env` if needed. Default: `ALLOWED_DATA_DIR=./safe_data`.

Add at least one UTF-8 text file under `safe_data/` for manual testing, for example:

```bash
printf 'Hello, MCP workshop.\n' > safe_data/demo.txt
```

### 3. Run tests

```bash
pytest
```

### 4. Run the MCP server (stdio)

From the **repository root**:

```bash
python -m src.server
```

The process speaks MCP JSON-RPC over **stdin/stdout**. Do **not** add `print()` debugging; use the logger in `src/logger.py` (stderr only). See **The stdio rule** in [`curriculum.md`](curriculum.md).

### 5. MCP Inspector (official)

In a **separate** terminal (server process is usually spawned by the Inspector — you do not need `python -m src.server` running in parallel unless you are debugging):

```bash
npx -y @modelcontextprotocol/inspector
```

In the Inspector UI, connect using **stdio**:

| Field | Example |
|--------|---------|
| Command | `python` (or the full path to your venv’s Python) |
| Arguments | `-m`, `src.server` |
| Working directory | Root of this repository |
| Environment | `ALLOWED_DATA_DIR` = absolute path to `./safe_data` (recommended) |

Then list tools and invoke **`read_secure_file`** with a relative path like `demo.txt`.

### 6. Claude Desktop

Use [`claude_desktop_config.json`](claude_desktop_config.json) as a **template**. Copy the `workshop-file-server` entry into your real Claude Desktop MCP config and replace placeholders with **absolute** paths on your machine. Restart Claude Desktop after editing.

Official docs: [Model Context Protocol](https://modelcontextprotocol.io) and the [Python SDK](https://github.com/modelcontextprotocol/python-sdk).

## Repository layout

| Path | Purpose |
|------|---------|
| `curriculum.md` | 120-minute facilitator itinerary |
| `src/server.py` | FastMCP server and `read_secure_file` tool |
| `src/logger.py` | Logging to **stderr** (stdio-safe) |
| `tests/test_server.py` | Unit tests, including path-traversal |
| `safe_data/` | Allow-listed mock files (add your own) |
| `claude_desktop_config.json` | Template for Claude Desktop |
| `.env.example` | Environment variable template |

## License

MIT (align with your organization’s policy if bundling for a course).
