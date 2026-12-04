"""Turn the raw workbook sheets into a clean star schema.

Output tables (all snake_case):
  fact_sales      one row per sales order line, with profit columns derived
  dim_date        calendar + fiscal attributes (fiscal year starts 1 July)
  dim_product     product -> model -> subcategory -> category
  dim_customer    internet customers
  dim_reseller    reseller stores
  dim_territory   sales territory -> country -> group
"""
from __future__ import annotations

import re

import numpy as np
import pandas as pd

NOT_APPLICABLE = "[Not Applicable]"
UNKNOWN_KEY = -1  # the source uses -1 for "no customer" / "no reseller"


def snake(name: str) -> str:
    """'Order Quantity' -> 'order_quantity', 'State-Province' -> 'state_province'."""
    name = re.sub(r"[^0-9a-zA-Z]+", "_", name.strip())
    name = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name)
    return name.strip("_").lower()


def snake_columns(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={c: snake(c) for c in df.columns})


def key_to_date(key: pd.Series) -> pd.Series:
    """20170702 -> 2017-07-02. Missing keys stay missing (NaT)."""
    as_text = key.astype("Int64").astype("string")
    return pd.to_datetime(as_text, format="%Y%m%d", errors="coerce")


def build_fact_sales(sales: pd.DataFrame, sales_order: pd.DataFrame) -> pd.DataFrame:
    s = snake_columns(sales)
    so = snake_columns(sales_order)[["sales_order_line_key", "channel", "sales_order"]]
    df = s.merge(so, on="sales_order_line_key", how="left", validate="one_to_one")

    df["order_date"] = key_to_date(df["order_date_key"])
    df["due_date"] = key_to_date(df["due_date_key"])
    df["ship_date"] = key_to_date(df["ship_date_key"])

    # -1 means "not applicable" (internet orders have no reseller and vice versa).
    for col in ("customer_key", "reseller_key"):
        df[col] = df[col].astype("Int64").mask(df[col] == UNKNOWN_KEY)

    # The discount-percent column is always 0 in this extract, but Sales Amount is
    # sometimes below Extended Amount. The difference is the real discount.
    df["discount_amount"] = (df["extended_amount"] - df["sales_amount"]).round(4)
    df["gross_profit"] = (df["sales_amount"] - df["total_product_cost"]).round(4)
    df["ship_days"] = (df["ship_date"] - df["order_date"]).dt.days.astype("Int64")

    df = df.rename(columns={"order_quantity": "quantity", "sales_territory_key": "territory_key"})
    cols = [
        "sales_order_line_key", "sales_order", "channel",
        "order_date", "due_date", "ship_date", "ship_days",
        "product_key", "customer_key", "reseller_key", "territory_key",
        "quantity", "unit_price", "product_standard_cost",
        "extended_amount", "discount_amount", "sales_amount",
        "total_product_cost", "gross_profit",
    ]
    return df[cols].sort_values("sales_order_line_key").reset_index(drop=True)


def build_dim_date(date: pd.DataFrame) -> pd.DataFrame:
    d = snake_columns(date)
    out = pd.DataFrame({
        "date_key": d["date_key"].astype(int),
        "date": pd.to_datetime(d["date"]),
    })
    out["year"] = out["date"].dt.year
    out["month_number"] = out["date"].dt.month
    out["month_name"] = out["date"].dt.strftime("%b")
    out["month_start"] = out["date"].dt.to_period("M").dt.to_timestamp()
    out["fiscal_year"] = d["fiscal_year"]          # e.g. FY2018 = Jul 2017 - Jun 2018
    out["fiscal_quarter"] = d["fiscal_quarter"]    # e.g. FY2018 Q1
    out["fiscal_month_number"] = (out["month_number"] - 7) % 12 + 1  # Jul = 1
    return out


def build_dim_product(product: pd.DataFrame) -> pd.DataFrame:
    p = snake_columns(product)
    p = p.rename(columns={"product": "product_name"})
    return p[["product_key", "sku", "product_name", "model", "subcategory", "category",
              "color", "standard_cost", "list_price"]]


def _drop_not_applicable(df: pd.DataFrame, key: str) -> pd.DataFrame:
    return df[df[key] != UNKNOWN_KEY].reset_index(drop=True)


def build_dim_customer(customer: pd.DataFrame) -> pd.DataFrame:
    c = _drop_not_applicable(snake_columns(customer), "customer_key")
    return c.rename(columns={"customer": "customer_name", "country_region": "country"})


def build_dim_reseller(reseller: pd.DataFrame) -> pd.DataFrame:
    r = _drop_not_applicable(snake_columns(reseller), "reseller_key")
    return r.rename(columns={"reseller": "reseller_name", "country_region": "country"})


def build_dim_territory(territory: pd.DataFrame) -> pd.DataFrame:
    t = snake_columns(territory).rename(columns={"sales_territory_key": "territory_key",
                                                  "group": "territory_group"})
    return t[["territory_key", "region", "country", "territory_group"]]


def build_star_schema(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    return {
        "fact_sales": build_fact_sales(raw["sales"], raw["sales_order"]),
        "dim_date": build_dim_date(raw["date"]),
        "dim_product": build_dim_product(raw["product"]),
        "dim_customer": build_dim_customer(raw["customer"]),
        "dim_reseller": build_dim_reseller(raw["reseller"]),
        "dim_territory": build_dim_territory(raw["territory"]),
    }


def validate(tables: dict[str, pd.DataFrame]) -> list[str]:
    """Return a list of data-quality problems. An empty list means all checks pass."""
    f = tables["fact_sales"]
    problems: list[str] = []

    def check(ok: bool, message: str) -> None:
        if not ok:
            problems.append(message)

    check(f["sales_order_line_key"].is_unique, "duplicate sales_order_line_key")
    check(f["channel"].isin(["Internet", "Reseller"]).all(), "unexpected channel value")
    check((f["quantity"] > 0).all(), "non-positive quantity")
    check((f["sales_amount"] > 0).all(), "non-positive sales_amount")
    check(f["order_date"].notna().all(), "order_date could not be parsed")
    check(np.allclose(f["unit_price"] * f["quantity"], f["extended_amount"], atol=0.01),
          "extended_amount != unit_price * quantity")
    check(np.allclose(f["product_standard_cost"] * f["quantity"], f["total_product_cost"], atol=0.01),
          "total_product_cost != standard cost * quantity")
    check((f["discount_amount"] >= -0.01).all(), "sales_amount above extended_amount")
    shipped = f["ship_days"].dropna()
    check((shipped >= 0).all(), "ship_date before order_date")

    # Every internet line has a customer and no reseller; every reseller line the reverse.
    internet = f["channel"] == "Internet"
    check(f.loc[internet, "customer_key"].notna().all(), "internet line without customer")
    check(f.loc[internet, "reseller_key"].isna().all(), "internet line with reseller")
    check(f.loc[~internet, "reseller_key"].notna().all(), "reseller line without reseller")

    # Referential integrity against the dimensions.
    for col, dim, dim_key in [
        ("product_key", "dim_product", "product_key"),
        ("territory_key", "dim_territory", "territory_key"),
        ("customer_key", "dim_customer", "customer_key"),
        ("reseller_key", "dim_reseller", "reseller_key"),
    ]:
        keys = f[col].dropna()
        missing = ~keys.isin(tables[dim][dim_key])
        check(not missing.any(), f"{missing.sum()} fact rows with {col} not in {dim}")

    dates = tables["dim_date"]["date"]
    check(f["order_date"].between(dates.min(), dates.max()).all(), "order_date outside dim_date")
    return problems
