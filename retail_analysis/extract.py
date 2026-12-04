"""Download the source workbook (once) and read its sheets into DataFrames."""
from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

import pandas as pd

from . import config

# Workbook sheet name -> short table name used in the code.
SHEETS = {
    "Sales_data": "sales",
    "Sales Order_data": "sales_order",
    "Product_data": "product",
    "Customer_data": "customer",
    "Reseller_data": "reseller",
    "Sales Territory_data": "territory",
    "Date_data": "date",
}


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(dest: Path = config.RAW_FILE, url: str = config.SOURCE_URL) -> Path:
    """Download the workbook if it is missing, then verify its checksum."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        print(f"Downloading {url}")
        tmp = dest.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(dest)
    actual = sha256_of(dest)
    if actual != config.SOURCE_SHA256:
        raise ValueError(
            f"Checksum mismatch for {dest.name}: expected {config.SOURCE_SHA256}, got {actual}. "
            "Delete the file and run again."
        )
    return dest


def read_workbook(path: Path = config.RAW_FILE) -> dict[str, pd.DataFrame]:
    """Read every sheet we use, keyed by short table name."""
    frames = pd.read_excel(path, sheet_name=list(SHEETS))
    return {SHEETS[name]: df for name, df in frames.items()}
