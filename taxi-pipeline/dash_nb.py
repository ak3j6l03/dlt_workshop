# future annotations required by some later functions
from __future__ import annotations

import marimo

__generated_with = "0.20.2"
app = marimo.App()


@app.cell

def _():
        # import the shared helpers rather than redefining them
    import sys
    from pathlib import Path
    from typing import Dict

    from dash_core import (
        load_duckdb_tables,
        export_tables_to_parquet,
    )

    # no other code required; the helper functions are ready to use

    # argument parsing and execution
    import argparse

    parser = argparse.ArgumentParser(description="Prepare taxi pipeline data for Marimo visualisation")
    parser.add_argument("--db", help="Path to DuckDB file", default=None)
    parser.add_argument("--out", help="Output folder for parquet files", default="marimo_input")
    args = parser.parse_args()

    try:
        tables = load_duckdb_tables(args.db)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        raise SystemExit(2)

    if not tables:
        print("No tables found in DuckDB.")
        raise SystemExit(0)

    out_path = export_tables_to_parquet(tables, args.out)
    print(f"Exported {len(tables)} tables to: {out_path}")

    print("\nNext steps for Marimo notebook:")
    print("- In your Marimo notebook, point the dataset loader to the parquet folder.")
    print("- Example: load the parquet files as pandas DataFrames and visualise interactively.")

    return load_duckdb_tables


@app.cell
def _(load_duckdb_tables):
    """Payment‑type statistics cell with separate blocks.

    The loader is injected by Marimo as a parameter so we don't rely on globals.
    """
    # load the trips table
    _tables = load_duckdb_tables()
    trips = _tables.get("taxi_pipeline_dataset.trips")
    if trips is None:
        raise RuntimeError("trips table not found in DuckDB")

    # count unique payment types
    payment_counts = (
        trips["payment_type"]
        .value_counts()
        .rename_axis("payment_type")
        .reset_index(name="count")
    )

    # render separate blocks: header + table, header + chart
    from marimo import output, md
    output.append(md("### Payment type counts"))
    output.append(payment_counts)

    output.append(md("### Payment type distribution chart"))

    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    payment_counts.plot.bar(x="payment_type", y="count", ax=ax)
    ax.set_title("Payment type distribution")
    ax.set_xlabel("payment_type")
    ax.set_ylabel("count")

    import marimo as mo
    output.append(mo.mpl.interactive(fig))


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
