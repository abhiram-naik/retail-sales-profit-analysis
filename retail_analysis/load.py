"""Write the star schema to CSV (for Power BI) and to a DuckDB file (for SQL)."""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from . import config

TABLE_ORDER = ["dim_date", "dim_product", "dim_customer", "dim_reseller", "dim_territory", "fact_sales"]


def write_csvs(tables: dict[str, pd.DataFrame], out_dir: Path = config.PROCESSED_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in TABLE_ORDER:
        df = tables[name].copy()
        for col in df.select_dtypes(include="datetime").columns:
            df[col] = df[col].dt.strftime("%Y-%m-%d")
        df.to_csv(out_dir / f"{name}.csv", index=False)


def read_csvs(in_dir: Path = config.PROCESSED_DIR) -> dict[str, pd.DataFrame]:
    """Read the processed CSVs back with proper dtypes."""
    date_cols = {"fact_sales": ["order_date", "due_date", "ship_date"],
                 "dim_date": ["date", "month_start"]}
    tables = {}
    for name in TABLE_ORDER:
        df = pd.read_csv(in_dir / f"{name}.csv", parse_dates=date_cols.get(name, []))
        for col in ("customer_key", "reseller_key", "ship_days"):
            if col in df.columns:
                df[col] = df[col].astype("Int64")
        tables[name] = df
    return tables


def build_warehouse(tables: dict[str, pd.DataFrame], path: Path | str = config.WAREHOUSE_PATH) -> duckdb.DuckDBPyConnection:
    """Create (or replace) a DuckDB database holding every table. Use ':memory:' for tests."""
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).unlink(missing_ok=True)
    con = duckdb.connect(str(path))
    for name in TABLE_ORDER:
        df = tables[name]
        con.register("tmp_df", df)
        con.execute(f"CREATE TABLE {name} AS SELECT * FROM tmp_df")
        con.unregister("tmp_df")
    con.execute((config.SQL_DIR / "views.sql").read_text())
    return con
