from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict

import duckdb
import pandas as pd


def default_db_path() -> Path:
    """Return path to taxi_pipeline.duckdb located at repo root."""
    return Path(__file__).resolve().parents[1] / "taxi_pipeline.duckdb"


def load_duckdb_tables(db_path: str | Path | None = None) -> Dict[str, pd.DataFrame]:
    """Load all top-level tables from a DuckDB file into pandas DataFrames.

    Returns a dict mapping schema.table -> DataFrame.
    """
    db_path = Path(db_path) if db_path else default_db_path()
    if not db_path.exists():
        raise FileNotFoundError(f"DuckDB file not found: {db_path}")

    con = duckdb.connect(str(db_path))
    rows = con.execute(
        """
        SELECT table_schema, table_name
        FROM information_schema.tables
        WHERE table_type='BASE TABLE'
          AND table_schema NOT IN ('information_schema', 'pg_catalog')
        """
    ).fetchall()
    tables = [f"{schema}.{name}" for schema, name in rows]

    out: Dict[str, pd.DataFrame] = {}
    for t in tables:
        try:
            out[t] = con.execute(f"SELECT * FROM {t}").df()
        except Exception:
            print(f"Warning: failed to read table: {t}", file=sys.stderr)
    con.close()
    return out


def export_tables_to_parquet(tables: Dict[str, pd.DataFrame], out_dir: str | Path = "marimo_input") -> Path:
    """Write each table as a Parquet file into `out_dir` and return the path."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        fname = f"{name}.parquet"
        # replace schema dot with underscore to avoid nested directories
        safe_name = fname.replace('.', '_')
        path = out / safe_name
        df.to_parquet(path, index=False)
    return out
