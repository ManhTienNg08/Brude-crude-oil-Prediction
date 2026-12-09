"""Download the current Brent daily price file and compare it with the committed snapshot.

The committed snapshot (data/brent-daily.csv) is what every result uses. This script
never overwrites it: it writes the fresh copy to data/brent-daily-latest.csv and prints
both SHA-256 hashes so you can decide whether to replace the snapshot.

Usage:
    python scripts/download_data.py
"""
from __future__ import annotations

import hashlib
import pathlib
import urllib.request

URL = "https://raw.githubusercontent.com/datasets/oil-prices/main/data/brent-daily.csv"
ROOT = pathlib.Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "data" / "brent-daily.csv"
LATEST = ROOT / "data" / "brent-daily-latest.csv"


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    with urllib.request.urlopen(URL, timeout=60) as response:
        payload = response.read()
    if not payload.startswith(b"Date,Price"):
        raise RuntimeError("Unexpected content from " + URL + "; nothing was written.")
    LATEST.write_bytes(payload)
    n_rows = payload.count(b"\n") - 1
    last_line = payload.strip().splitlines()[-1].decode()
    print(f"downloaded {n_rows} rows, last row {last_line}")
    print(f"latest   SHA-256 {sha256(LATEST)}  ({LATEST.relative_to(ROOT)})")
    print(f"snapshot SHA-256 {sha256(SNAPSHOT)}  ({SNAPSHOT.relative_to(ROOT)})")
    print("The snapshot was not changed.")


if __name__ == "__main__":
    main()
