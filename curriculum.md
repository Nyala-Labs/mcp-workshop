# MCP Workshop — 120-minute itinerary

**Total time:** 120 minutes (strict)  
**Outcome:** Students ship a Python MCP server with a secure file-reading tool, validate it in the MCP Inspector, and connect it to Claude Desktop.

---

## The stdio rule (read this first)

> **Warning — never corrupt the protocol stream**
>
> MCP over **stdio** uses **standard output (stdout)** exclusively for **JSON-RPC protocol messages**. Any extra bytes on stdout—`print()`, logging misconfigured to stdout, tracebacks from libraries, or debug prints—will **break** clients (Claude Desktop, Inspector, IDE hosts).
>
> **Do:** route application logs to **stderr** (see `src/logger.py`) or to a **log file**. Use `logging` with `StreamHandler(sys.stderr)`.
>
> **Do not:** use bare `print()` for logging or debugging in the MCP server process.

This is non-negotiable in production MCP servers. The workshop code demonstrates the correct pattern.

---

## Block 1 — Intro to MCP architecture (15 min)

**Goal:** Everyone can name the three roles and one transport used today.

- **Host:** The application that runs the LLM and orchestrates sessions (e.g. Claude Desktop, Cursor, custom agent).
- **Client:** The MCP client inside the host that speaks the protocol to servers (often embedded; students rarely implement this in hour one).
- **Server:** Your process (today: Python) exposing **tools** / resources / prompts over a transport.
- **Transport (today):** **stdio** — JSON-RPC lines on stdin/stdout; the host spawns your server as a subprocess.

**Activity (5 min):** Sketch Host → Client → Server on the whiteboard; trace where user secrets *should not* go (server logs on stderr, not stdout).

---

## Block 2 — Environment setup (20 min)

**Goal:** Python env, dependencies, and repo layout run locally.

- Install **Python 3.10+**, **Node.js** (for `npx`), and optionally **uv** or **pip**.
- Clone this repo; create a virtual environment; install deps from `pyproject.toml` / `requirements.txt`.
- Copy `.env.example` → `.env` and set `ALLOWED_DATA_DIR` (defaults to `./safe_data`).
- Add a mock file under `safe_data/` (e.g. `echo "Hello MCP" > safe_data/demo.txt`).
- **Sanity check:** `pytest` passes (see `tests/test_server.py`).

**Stretch:** Discuss pinning `mcp[cli]` versions for reproducible workshops.

---

## Block 3 — Building the Python MCP server (30 min)

**Goal:** Read `src/server.py` and understand FastMCP + one tool.

- **FastMCP:** `server = FastMCP("workshop-file-server")` — the named server shows up in client UIs.
- **Tool:** `@server.tool()` on `read_secure_file` — maps to an MCP “tool” the model can call.
- **Security:** Paths are **relative** to `ALLOWED_DATA_DIR`; resolve + `relative_to` prevents **path traversal** (`..` segments).
- **Logging:** Import logger from `src/logger.py` — logs go to **stderr** only.

**Live coding option:** Change the tool docstring and reload in Inspector to see schema updates.

---

## Block 4 — The “Aha!” moment: MCP Inspector & Claude Desktop (40 min)

**Goal:** End-to-end tool call from a real host.

### Part A — Run the server (stdio)

From the **repository root** (so imports and `.env` resolve predictably):

```bash
python -m src.server
```

Leave this process **running** only when debugging manually; Inspector/Desktop typically **spawn** the server for you.

### Part B — MCP Inspector (official)

In a **second** terminal:

```bash
npx -y @modelcontextprotocol/inspector
```

In the Inspector UI:

1. Choose **stdio** transport (not HTTP for this workshop server).
2. **Command:** `python` (or your venv’s `python`).
3. **Args:** `-m`, `src.server`.
4. **Working directory:** root of this repo.
5. Optionally set env `ALLOWED_DATA_DIR` to an absolute path to `safe_data/`.

**Aha:** List tools → invoke `read_secure_file` with `file_path` = `demo.txt` → see file contents. Toggle logging on stderr and confirm **no** junk on stdout.

### Part C — Claude Desktop

1. Open the template `claude_desktop_config.json` in this repo.
2. Merge the `workshop-file-server` entry into your real Claude Desktop config (path depends on OS; see README).
3. Use **absolute** paths in `env` for production clarity.
4. Restart Claude Desktop; confirm the tool appears and reads only under `safe_data/`.

**Failure modes:** `print()` in server → protocol errors; wrong cwd → file not found; relative `ALLOWED_DATA_DIR` confusion → fix with absolute paths.

---

## Block 5 — Industry tour (15 min)

**Goal:** Connect the exercise to how teams ship MCP.

- **Versioning & supply chain:** Pin SDK versions; review release notes for `mcp` breaking changes.
- **Security:** Tool authz, path traversal, secret redaction in logs, least-privilege file access.
- **Observability:** stderr/file logs, never stdout; optional OpenTelemetry later.
- **Testing:** Unit-test the security gate (`secure_read_text`), not only happy paths.
- **Distribution:** `uv`/wheels, Docker, or signed binaries — stdio servers must still respect the stdout rule inside containers.
- **Where to go next:** Remote transports (HTTP/SSE), OAuth in MCP, multi-server composition in hosts.

**Closing (2 min):** Q&A; point to [modelcontextprotocol.io](https://modelcontextprotocol.io) and the official Python SDK docs.

---

## Time check

| Block | Minutes |
|-------|--------:|
| Intro architecture | 15 |
| Environment setup | 20 |
| Build Python server | 30 |
| Inspector & Claude Desktop | 40 |
| Industry tour | 15 |
| **Total** | **120** |

If you run short, spend extra time on **path safety** and the **stdio rule**; if long, trim optional stretches in Block 2.
