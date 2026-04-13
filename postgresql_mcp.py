# PostgreSQL MCP server — simple style (like a normal Python script + MCP tools).
# Cursor starts this file; it talks to Postgres and exposes tools the AI can call.

import os

import psycopg2
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("PostgreSQL Store")


def open_db():
    """Open one connection. Uses DATABASE_URL if set, else the DB_* variables."""
    url = os.getenv("DATABASE_URL")
    if url:
        return psycopg2.connect(url)
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME", "postgres"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD") or os.getenv("DB_PASS") or "",
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
    )


def rows_to_string(rows):
    """Turn query results into plain text for the AI to read."""
    return str(rows)


# --- Tools (same ideas as postgresql.py, but each tool opens/closes its own connection) ---


@mcp.tool()
def get_data(table_name: str, columns: str = "*") -> str:
    """Read rows: SELECT columns FROM table_name."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(f"SELECT {columns} FROM {table_name}")
        rows = cur.fetchall()
        cur.close()
    return rows_to_string(rows)


@mcp.tool()
def insert_data(table_name: str, columns: str, values: str) -> str:
    """Insert one row. columns = "a, b, c" and values = "1, 2, 3" (SQL literals, same as your script)."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(f"INSERT INTO {table_name} ({columns}) VALUES ({values})")
        conn.commit()
        cur.close()
    return "ok: inserted"


@mcp.tool()
def update_data(table_name: str, set_clause: str) -> str:
    """Update rows. set_clause is the part after SET, e.g. 'price = 10 WHERE order_id = 1'."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(f"UPDATE {table_name} SET {set_clause}")
        conn.commit()
        n = cur.rowcount
        cur.close()
    return f"ok: updated {n} row(s)"


@mcp.tool()
def delete_data(table_name: str, column: str, value: str) -> str:
    """Delete rows where column = value (value is used as a SQL literal; quote strings yourself in value)."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(f"DELETE FROM {table_name} WHERE {column} = {value}")
        conn.commit()
        n = cur.rowcount
        cur.close()
    return f"ok: deleted {n} row(s)"


@mcp.tool()
def create_table(table_name: str, columns: str) -> str:
    """Create table. columns = inside the parentheses, e.g. "id SERIAL PRIMARY KEY, name TEXT"."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(f"CREATE TABLE {table_name} ({columns})")
        conn.commit()
        cur.close()
    return f"ok: created table {table_name}"


@mcp.tool()
def drop_table(table_name: str) -> str:
    """Drop a table."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(f"DROP TABLE IF EXISTS {table_name}")
        conn.commit()
        cur.close()
    return f"ok: dropped {table_name}"


@mcp.tool()
def truncate_table(table_name: str) -> str:
    """Remove all rows from a table."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(f"TRUNCATE TABLE {table_name}")
        conn.commit()
        cur.close()
    return f"ok: truncated {table_name}"


@mcp.tool()
def rename_table(old_name: str, new_name: str) -> str:
    """Rename a table (PostgreSQL syntax)."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(f"ALTER TABLE {old_name} RENAME TO {new_name}")
        conn.commit()
        cur.close()
    return f"ok: renamed {old_name} -> {new_name}"


@mcp.tool()
def run_select(query: str) -> str:
    """Run a SELECT query you type yourself. Only use for reading data."""
    q = query.strip()
    if not q.upper().startswith("SELECT"):
        return "error: only SELECT is allowed in run_select"
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(q)
        rows = cur.fetchall()
        cur.close()
    return rows_to_string(rows)


@mcp.tool()
def list_tables() -> str:
    """List table names in the public schema."""
    with open_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
            ORDER BY table_name
            """
        )
        rows = cur.fetchall()
        cur.close()
    return rows_to_string(rows)


# Important: start the MCP server only after all tools are defined above.
if __name__ == "__main__":
    mcp.run(transport="stdio")
