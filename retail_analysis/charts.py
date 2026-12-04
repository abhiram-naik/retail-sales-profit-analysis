"""Static PNG charts for the README, built from the SQL result tables."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import pandas as pd  # noqa: E402

from . import config  # noqa: E402

BLUE, ORANGE, AQUA, RED = "#257de0", "#f47230", "#00b894", "#ec4647"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
CHANNEL_COLORS = {"Internet": BLUE, "Reseller": ORANGE}

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 160,
    "font.size": 10,
    "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED,
    "axes.titlecolor": TEXT,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "legend.frameon": False,
})

def _fmt_millions(v: float, _pos=None) -> str:
    sign, m = ("-" if v < 0 else ""), abs(v) / 1e6
    return f"{sign}${m:,.0f}M" if m == int(m) else f"{sign}${m:,.1f}M"


millions = mticker.FuncFormatter(_fmt_millions)


def _save(fig, out_dir: Path, name: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return path


def fiscal_year_kpis(df: pd.DataFrame, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = range(len(df))
    w = 0.38
    ax.bar([i - w / 2 for i in x], df["revenue"], w, color=BLUE, label="Revenue")
    ax.bar([i + w / 2 for i in x], df["gross_profit"], w, color=AQUA, label="Gross profit")
    for i, row in df.reset_index(drop=True).iterrows():
        ax.text(i - w / 2, row["revenue"], f"${row['revenue'] / 1e6:.1f}M", ha="center", va="bottom", color=TEXT, fontsize=9)
        ax.text(i + w / 2, row["gross_profit"], f"{row['margin_pct']:.1f}% margin", ha="center", va="bottom", color=TEXT, fontsize=9)
    ax.set_xticks(list(x), df["fiscal_year"])
    ax.yaxis.set_major_formatter(millions)
    ax.grid(axis="x", visible=False)
    growth = df["revenue"].iloc[-1] / df["revenue"].iloc[0] * 100 - 100
    ax.set_title(f"Revenue grew {growth:.0f}% from {df['fiscal_year'].iloc[0]} to {df['fiscal_year'].iloc[-1]}; "
                 f"margin stayed {df['margin_pct'].min():.0f}-{df['margin_pct'].max():.0f}%")
    ax.legend(loc="upper left")
    return _save(fig, out_dir, "01_fiscal_year_kpis")


def monthly_trend(df: pd.DataFrame, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for channel, part in df.groupby("channel"):
        part = part.sort_values("month_start")
        ax.plot(part["month_start"], part["revenue"], color=CHANNEL_COLORS[channel], lw=2, label=channel,
                marker="o", ms=3)
    ax.yaxis.set_major_formatter(millions)
    ax.set_title("Monthly revenue by channel (Jul 2017 to Jun 2020)")
    ax.set_ylabel("Revenue")
    ax.legend(loc="upper left")
    ax.annotate("Jun 2020 is partial\n(data ends 15 Jun)", xy=(df["month_start"].max(), 0), xytext=(-110, 40),
                textcoords="offset points", color=MUTED, fontsize=8)
    return _save(fig, out_dir, "02_monthly_trend")


def channel_split(df: pd.DataFrame, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 3.2))
    metrics = [("revenue_share_pct", "Share of revenue"), ("profit_share_pct", "Share of gross profit")]
    for row_i, (col, label) in enumerate(metrics):
        left = 0
        for _, r in df.sort_values("channel").iterrows():
            ax.barh(row_i, r[col], left=left, color=CHANNEL_COLORS[r["channel"]], edgecolor="white", linewidth=2,
                    label=r["channel"] if row_i == 0 else None)
            if r[col] > 6:
                ax.text(left + r[col] / 2, row_i, f"{r['channel']}\n{r[col]:.0f}%", ha="center", va="center",
                        color="white", fontsize=9, fontweight="bold")
            left += r[col]
    ax.set_yticks([0, 1], [m[1] for m in metrics])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(False)
    res = df.set_index("channel").loc["Reseller"]
    ax.set_title(f"Resellers bring {res['revenue_share_pct']:.0f}% of revenue but only "
                 f"{res['profit_share_pct']:.0f}% of gross profit")
    ax.legend(loc="lower right", bbox_to_anchor=(1, -0.45), ncol=2)
    return _save(fig, out_dir, "03_channel_split")


def _short_money(v: float) -> str:
    sign, a = ("-" if v < 0 else ""), abs(v)
    return f"{sign}${a / 1e6:,.2f}M" if a >= 1e5 else f"{sign}${a / 1e3:,.0f}K"


def subcategory_profit(df: pd.DataFrame, out_dir: Path) -> Path:
    reseller = df[df["channel"] == "Reseller"].sort_values("gross_profit")
    shown = pd.concat([reseller.head(5), reseller.tail(5)]).drop_duplicates()
    fig, ax = plt.subplots(figsize=(8, 4.6))
    colors = [RED if v < 0 else BLUE for v in shown["gross_profit"]]
    ax.barh(shown["subcategory"], shown["gross_profit"], color=colors, height=0.6)
    ax.axvline(0, color=MUTED, lw=1)
    ax.xaxis.set_major_formatter(millions)
    ax.set_xlim(shown["gross_profit"].min() * 1.45, shown["gross_profit"].max() * 1.6)
    ax.grid(axis="y", visible=False)
    for y, v in enumerate(shown["gross_profit"]):
        ax.text(v, y, f" {_short_money(v)} ", va="center", ha="left" if v >= 0 else "right", color=TEXT, fontsize=8)
    ax.set_title("Reseller channel: bikes and jerseys lose money")
    ax.set_xlabel("Gross profit, reseller channel, FY2018 to FY2020 (5 worst and 5 best subcategories; red = loss)")
    return _save(fig, out_dir, "04_reseller_subcategory_profit")


def price_vs_cost(df: pd.DataFrame, out_dir: Path) -> Path:
    reseller = df[df["channel"] == "Reseller"].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = range(len(reseller))
    w = 0.38
    ax.bar([i - w / 2 for i in x], reseller["price_as_pct_of_list"], w, color=ORANGE, label="Price charged (% of list)")
    ax.bar([i + w / 2 for i in x], reseller["cost_as_pct_of_list"], w, color="#9e9e9e", label="Product cost (% of list)")
    for i, r in reseller.iterrows():
        ax.text(i - w / 2, r["price_as_pct_of_list"], f"{r['price_as_pct_of_list']:.0f}%", ha="center", va="bottom", fontsize=9)
        ax.text(i + w / 2, r["cost_as_pct_of_list"], f"{r['cost_as_pct_of_list']:.0f}%", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(list(x), reseller["category"])
    ax.set_ylim(0, 80)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(axis="x", visible=False)
    bikes = reseller.set_index("category").loc["Bikes"]
    ax.set_title(f"Reseller bikes sell at {bikes['price_as_pct_of_list']:.0f}% of list price; "
                 f"their cost is {bikes['cost_as_pct_of_list']:.0f}% of list")
    ax.legend(loc="upper right")
    return _save(fig, out_dir, "05_reseller_price_vs_cost")


def territory(df: pd.DataFrame, out_dir: Path) -> Path:
    d = df.copy()
    d["label"] = d.apply(lambda r: r["region"] if r["country"] == "United States" else r["country"], axis=1)
    d.loc[d["country"] == "United States", "label"] = "US " + d["region"]
    d = d.sort_values("revenue")
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.barh(d["label"], d["revenue"], color=BLUE, height=0.6, label="Revenue")
    ax.barh(d["label"], d["gross_profit"], color=AQUA, height=0.6, label="Gross profit")
    for y, (_, r) in enumerate(d.iterrows()):
        ax.text(r["revenue"], y, f"  {r['margin_pct']:.1f}% margin", va="center", fontsize=8, color=TEXT)
    ax.xaxis.set_major_formatter(millions)
    ax.set_xlim(0, d["revenue"].max() * 1.25)
    ax.grid(axis="y", visible=False)
    ax.set_title("Revenue and gross profit by territory (FY2018 to FY2020)")
    ax.legend(loc="lower right")
    return _save(fig, out_dir, "06_territory")


def pareto(df: pd.DataFrame, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(df["cumulative_product_pct"], df["cumulative_profit_pct"], color=BLUE, lw=2)
    hit = df[df["cumulative_profit_pct"] >= 80].iloc[0]
    ax.axhline(80, color=MUTED, lw=1, ls="--")
    ax.scatter([hit["cumulative_product_pct"]], [hit["cumulative_profit_pct"]], color=BLUE, s=40, zorder=3)
    ax.annotate(f"{int(hit['profit_rank'])} products ({hit['cumulative_product_pct']:.0f}% of the range)\n"
                f"earn 80% of gross profit",
                xy=(hit["cumulative_product_pct"], hit["cumulative_profit_pct"]), xytext=(20, -45),
                textcoords="offset points", fontsize=9, color=TEXT)
    ax.xaxis.set_major_formatter(mticker.PercentFormatter())
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_xlabel("Products, ranked by gross profit")
    ax.set_ylabel("Cumulative share of gross profit")
    peak = df["cumulative_profit_pct"].max()
    ax.text(72, 40, f"The curve peaks at {peak:.0f}% and falls back to 100%\nbecause the lowest-ranked products lose money.",
            fontsize=8, color=MUTED, ha="center")
    ax.set_title("Profit is concentrated in a small set of bikes")
    return _save(fig, out_dir, "07_product_pareto")


def customer_repeat(df: pd.DataFrame, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8, 3.8))
    x = range(len(df))
    w = 0.38
    ax.bar([i - w / 2 for i in x], df["customer_share_pct"], w, color=BLUE, label="Share of customers")
    ax.bar([i + w / 2 for i in x], df["revenue_share_pct"], w, color=AQUA, label="Share of revenue")
    for i, r in df.reset_index(drop=True).iterrows():
        ax.text(i - w / 2, r["customer_share_pct"], f"{r['customer_share_pct']:.0f}%", ha="center", va="bottom", fontsize=9)
        ax.text(i + w / 2, r["revenue_share_pct"], f"{r['revenue_share_pct']:.0f}%", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(list(x), df["order_bucket"])
    ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.set_ylim(0, 75)
    ax.grid(axis="x", visible=False)
    rep = df[df["order_bucket"] != "1 order"]
    ax.set_title(f"Internet: {rep['customer_share_pct'].sum():.0f}% of customers are repeat buyers "
                 f"and bring {rep['revenue_share_pct'].sum():.0f}% of revenue")
    ax.legend(loc="upper right")
    return _save(fig, out_dir, "08_customer_repeat")


def make_all(results: dict[str, pd.DataFrame], out_dir: Path = config.FIGURES_DIR) -> list[Path]:
    return [
        fiscal_year_kpis(results["01_kpis_by_fiscal_year"], out_dir),
        monthly_trend(results["02_monthly_trend"], out_dir),
        channel_split(results["03_channel_profitability"], out_dir),
        subcategory_profit(results["04_category_margin"], out_dir),
        price_vs_cost(results["06_price_vs_cost"], out_dir),
        territory(results["07_territory_performance"], out_dir),
        pareto(results["08_product_pareto"], out_dir),
        customer_repeat(results["10_customer_repeat"], out_dir),
    ]
