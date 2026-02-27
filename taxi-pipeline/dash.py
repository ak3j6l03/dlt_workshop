import sys
import dash_core


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Prepare taxi pipeline data for Marimo visualisation")
    parser.add_argument("--db", help="Path to DuckDB file", default=None)
    parser.add_argument("--out", help="Output folder for parquet files", default="marimo_input")
    parser.add_argument("--stats", action="store_true",
                        help="Print simple statistics (e.g. payment_type counts) and exit")
    args = parser.parse_args()

    try:
        tables = dash_core.load_duckdb_tables(args.db)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        raise SystemExit(2)

    if args.stats:
        # show a few basic analytics and exit
        trips = tables.get("taxi_pipeline_dataset.trips")
        if trips is None:
            print("trips table not found in DuckDB.")
            raise SystemExit(1)
        print("payment_type counts:")
        print(trips["payment_type"].value_counts())
        # could add more metrics here
        raise SystemExit(0)

    if not tables:
        print("No tables found in DuckDB.")
        raise SystemExit(0)

    out_path = dash_core.export_tables_to_parquet(tables, args.out)
    print(f"Exported {len(tables)} tables to: {out_path}")

    print("\nNext steps for Marimo notebook:")
    print("- In your Marimo notebook, point the dataset loader to the parquet folder.")
    print("- Example: load the parquet files as pandas DataFrames and visualise interactively.")
