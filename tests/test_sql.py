import pytest

from retail_analysis import load, queries


@pytest.fixture
def results(tables):
    con = load.build_warehouse(tables, ":memory:")
    yield queries.run_all(con, out_dir=None)
    con.close()


def test_every_query_runs(results):
    assert len(results) == len(queries.query_files())
    for name, df in results.items():
        assert not df.empty, name


def test_channel_profitability_math(results):
    ch = results["03_channel_profitability"].set_index("channel")
    # Reseller: revenue 1100 + 20, profit (1100 - 1240) + (20 - 8)
    assert ch.loc["Reseller", "revenue"] == pytest.approx(1120.0)
    assert ch.loc["Reseller", "gross_profit"] == pytest.approx(-128.0)
    assert ch.loc["Reseller", "discount_given"] == pytest.approx(100.0)
    assert ch.loc["Internet", "gross_profit"] == pytest.approx(380.0 + 36.0)
    assert ch["revenue_share_pct"].sum() == pytest.approx(100.0)


def test_loss_lines_found(results):
    loss = results["05_loss_making_lines"]
    assert loss["loss_lines"].sum() == 1
    assert loss["loss_amount"].sum() == pytest.approx(-140.0)


def test_pareto_ends_at_100(results):
    pareto = results["08_product_pareto"]
    assert pareto["cumulative_profit_pct"].iloc[-1] == pytest.approx(100.0)
    assert pareto["profit_rank"].tolist() == list(range(1, len(pareto) + 1))


def test_customer_repeat_shares(results):
    rep = results["10_customer_repeat"]
    assert rep["customers"].sum() == 2
    assert rep["customer_share_pct"].sum() == pytest.approx(100.0)
