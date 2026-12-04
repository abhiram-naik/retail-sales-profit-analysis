"""Checks on the real processed dataset committed in data/processed/."""
import pytest

from retail_analysis import config, load, transform

pytestmark = pytest.mark.skipif(not (config.PROCESSED_DIR / "fact_sales.csv").exists(),
                                reason="processed data not present")


@pytest.fixture(scope="module")
def real_tables():
    return load.read_csvs()


def test_row_counts(real_tables):
    assert len(real_tables["fact_sales"]) == 121_253
    assert len(real_tables["dim_product"]) == 397


def test_all_quality_checks_pass(real_tables):
    assert transform.validate(real_tables) == []


def test_headline_totals(real_tables):
    f = real_tables["fact_sales"]
    assert f["sales_amount"].sum() == pytest.approx(109_809_274.2, rel=1e-6)
    assert f["gross_profit"].sum() == pytest.approx(12_551_366.25, rel=1e-6)
