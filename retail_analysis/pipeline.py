"""End-to-end pipeline: download -> clean -> validate -> load -> SQL -> charts -> findings.

Usage:
    python -m retail_analysis.pipeline            # full run (downloads the source once)
    python -m retail_analysis.pipeline --from-processed   # skip download, use data/processed/*.csv
"""
from __future__ import annotations

import argparse
import sys

from . import charts, config, extract, load, queries, report, transform


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from-processed", action="store_true",
                        help="read data/processed/*.csv instead of downloading the source workbook")
    args = parser.parse_args(argv)

    if args.from_processed:
        print("1/5 Reading processed CSVs")
        tables = load.read_csvs()
    else:
        print("1/5 Downloading and reading the source workbook")
        extract.download()
        tables = transform.build_star_schema(extract.read_workbook())

    print("2/5 Validating")
    problems = transform.validate(tables)
    if problems:
        for p in problems:
            print(f"  FAIL: {p}")
        return 1
    print(f"  all checks passed ({len(tables['fact_sales']):,} order lines)")

    print("3/5 Writing processed CSVs and the DuckDB warehouse")
    if not args.from_processed:
        load.write_csvs(tables)
    con = load.build_warehouse(tables)

    print("4/5 Running SQL analysis")
    results = queries.run_all(con)
    print(f"  {len(results)} queries -> {config.TABLES_DIR.relative_to(config.ROOT)}/")

    print("5/5 Charts and findings")
    paths = charts.make_all(results)
    report.write(results)
    print(f"  {len(paths)} charts -> {config.FIGURES_DIR.relative_to(config.ROOT)}/, reports/FINDINGS.md")
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
