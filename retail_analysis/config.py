"""Paths and dataset source. Everything is relative to the repo root."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
WAREHOUSE_PATH = DATA_DIR / "warehouse.duckdb"

SQL_DIR = ROOT / "sql"
REPORTS_DIR = ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"

# Source: Microsoft "powerbi-desktop-samples" repository (MIT License).
# Pinned to one commit so the numbers in this repo are reproducible.
SOURCE_COMMIT = "5b70f4219e748558394ecec59ba08c8fdd05e964"
SOURCE_URL = (
    "https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/"
    f"{SOURCE_COMMIT}/AdventureWorks%20Sales%20Sample/AdventureWorks%20Sales.xlsx"
)
SOURCE_SHA256 = "76fe718fb7806bc06f96b07f8e6835af22c1667f59157225cae6163827856df8"
RAW_FILE = RAW_DIR / "AdventureWorks Sales.xlsx"
