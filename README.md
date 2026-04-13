# PostgreSQL MCP Server

A small [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server that connects an AI assistant (for example in [Cursor](https://cursor.com)) to a **PostgreSQL** database. The assistant can list tables, run read queries, and perform basic CRUD-style operations through named tools.

## Prerequisites

- **Python** 3.10+ recommended  
- A running **PostgreSQL** instance you are allowed to connect to  
- **Cursor** (or another MCP client) if you want to use this from an editor

## Installation

1. Clone or copy this repository.
2. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   ```

3. Activate it:

   - **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
   - **macOS / Linux:** `source .venv/bin/activate`

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Configuration

Create a `.env` file in the project root (same folder as `postgresql_mcp.py`). The server loads it automatically.

### Option A — connection URL (recommended)

```env
DATABASE_URL=postgresql://USER:PASSWORD@HOST:5432/DATABASE_NAME
```

### Option B — separate variables

```env
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

`DB_PASS` is accepted as an alias for `DB_PASSWORD`.

**Security:** Do not commit `.env` or real passwords. Add `.env` to `.gitignore` before pushing to GitHub.

## Running the server

The MCP client (Cursor) normally starts this process for you. To verify the script loads:

```bash
python postgresql_mcp.py
```

It uses **stdio** transport — it is meant to be launched by an MCP host, not used as a standalone web service.

## Cursor MCP setup

In Cursor, open **Settings → MCP** (or edit your MCP config JSON) and add a server entry that runs this script with your Python interpreter.

Example (adjust paths to match your machine):

```json
{
  "mcpServers": {
    "postgresql-store": {
      "command": "python",
      "args": [
        "C:/path/to/postgresql_mcp_server/postgresql_mcp.py"
      ],
      "env": {}
    }
  }
}
```

If you rely on a virtual environment, set `command` to the venv’s `python` executable instead of the system `python`.

## Available tools

| Tool | Purpose |
|------|---------|
| `list_tables` | List base tables in the `public` schema |
| `get_data` | `SELECT` from a table (`columns` defaults to `*`) |
| `run_select` | Run a custom `SELECT` only (other statements rejected) |
| `insert_data` | `INSERT` one row (columns and values as SQL snippets) |
| `update_data` | `UPDATE` with a `SET ...` clause you provide |
| `delete_data` | `DELETE` where `column = value` |
| `create_table` | `CREATE TABLE` with column definitions inside parentheses |
| `drop_table` | `DROP TABLE IF EXISTS` |
| `truncate_table` | `TRUNCATE TABLE` |
| `rename_table` | `ALTER TABLE ... RENAME TO` |

## Security note

Table names, column names, and query fragments are interpolated into SQL strings. This is convenient but **not safe against untrusted input** (SQL injection risk). Use a dedicated database user with **least privilege**, and only connect to data you trust the AI to touch.

## Dependencies

See [`requirements.txt`](requirements.txt):

- `mcp` — MCP server framework (`FastMCP`)
- `psycopg2-binary` — PostgreSQL driver
- `python-dotenv` — load `.env` variables

