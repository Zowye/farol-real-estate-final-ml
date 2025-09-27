# app/services/db.py
# (DB access helpers using psycopg3)

import os
import psycopg
from typing import Dict, List

def _conn():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASS"),
    )

def fetch_schema_snapshot(
    include_schemas: List[str] | None = None,
    max_tables: int = 100,
    max_cols_per_table: int = 80
) -> Dict:
    """Return a compact snapshot of tables/columns/types for prompting."""
    include_filter = ""
    if include_schemas:
        placeholders = ",".join(["%s"] * len(include_schemas))
        include_filter = f"AND t.table_schema IN ({placeholders})"

    with _conn() as conn, conn.cursor() as cur:
        # Tables
        q_tables = f"""
            SELECT t.table_schema, t.table_name
            FROM information_schema.tables t
            WHERE t.table_type='BASE TABLE'
              AND t.table_schema NOT IN ('pg_catalog','information_schema')
              {include_filter}
            ORDER BY t.table_schema, t.table_name
            LIMIT %s
        """
        params = []
        if include_schemas: params.extend(include_schemas)
        params.append(max_tables)
        cur.execute(q_tables, params)
        tables = cur.fetchall()

        # Columns
        snapshot = {"tables": []}
        for sch, tbl in tables:
            cur.execute("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = %s AND table_name = %s
                ORDER BY ordinal_position
                LIMIT %s
            """, (sch, tbl, max_cols_per_table))
            cols = [{"name": c, "type": t} for c, t in cur.fetchall()]
            snapshot["tables"].append({"schema": sch, "name": tbl, "columns": cols})
        return snapshot

def execute_select(sql: str, max_rows: int = 200) -> tuple[list[str], list[list]]:
    """Execute safe SELECT and return (columns, rows)."""
    # Defensive: force small statement timeout and fetch cap.
    with _conn() as conn, conn.cursor() as cur:
        cur.execute("SET statement_timeout TO 3000")  # ms
        cur.execute(sql)
        colnames = [d[0] for d in cur.description]
        rows = cur.fetchall()
        if len(rows) > max_rows:
            rows = rows[:max_rows]
        # Normalize to plain Python types
        norm = [list(r) for r in rows]
        return colnames, norm
