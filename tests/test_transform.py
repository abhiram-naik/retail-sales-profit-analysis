import pandas as pd
import pytest

from retail_analysis import transform


@pytest.mark.parametrize("raw_name, expected", [
    ("Order Quantity", "order_quantity"),
    ("State-Province", "state_province"),
    ("SalesOrderLineKey", "sales_order_line_key"),
    ("Unit Price Discount Pct", "unit_price_discount_pct"),
])
def test_snake(raw_name, expected):
    assert transform.snake(raw_name) == expected


def test_key_to_date_handles_missing():
    out = transform.key_to_date(pd.Series([20200115, None]))
    assert out.iloc[0] == pd.Timestamp("2020-01-15")
    assert pd.isna(out.iloc[1])


def test_fact_sales_derived_columns(tables):
    f = tables["fact_sales"].set_index("sales_order_line_key")
    assert f.loc[1001, "discount_amount"] == 100.0
    assert f.loc[1001, "gross_profit"] == 1100.0 - 1240.0
    assert f.loc[1001, "ship_days"] == 7
    assert pd.isna(f.loc[3001, "ship_date"])
    assert f.loc[2001, "channel"] == "Internet"


def test_not_applicable_keys_become_null(tables):
    f = tables["fact_sales"].set_index("sales_order_line_key")
    assert pd.isna(f.loc[1001, "customer_key"])
    assert pd.isna(f.loc[2001, "reseller_key"])
    assert -1 not in tables["dim_customer"]["customer_key"].tolist()
    assert -1 not in tables["dim_reseller"]["reseller_key"].tolist()


def test_fiscal_month_starts_in_july(tables):
    d = tables["dim_date"].set_index("date")
    assert d.loc["2019-07-01", "fiscal_month_number"] == 1
    assert d.loc["2020-06-30", "fiscal_month_number"] == 12


def test_validate_passes_on_clean_data(tables):
    assert transform.validate(tables) == []


def test_validate_catches_duplicates_and_orphans(tables):
    f = tables["fact_sales"]
    broken = dict(tables)
    extra = f.iloc[[0]].copy()
    extra["product_key"] = 999
    broken["fact_sales"] = pd.concat([f, extra], ignore_index=True)
    problems = transform.validate(broken)
    assert "duplicate sales_order_line_key" in problems
    assert any("product_key not in dim_product" in p for p in problems)


def test_validate_catches_bad_cost(tables):
    broken = dict(tables)
    f = tables["fact_sales"].copy()
    f.loc[0, "total_product_cost"] += 50
    broken["fact_sales"] = f
    assert "total_product_cost != standard cost * quantity" in transform.validate(broken)
