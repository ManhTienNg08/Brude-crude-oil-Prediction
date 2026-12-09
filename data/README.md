# Data

## `brent-daily.csv`

Daily Europe Brent spot price FOB, in US dollars per barrel.

| Item | Value |
|---|---|
| Rows | 9,142 trading days (plus a header line) |
| Range | 1987-05-20 to 2026-12-01 |
| Columns | `Date` (YYYY-MM-DD), `Price` (USD/barrel) |
| SHA-256 | `a13b168a800c567c96ba0b671f22199b4d9a537631435271973608c135d86a2e` |
| Snapshot taken | 2026-12-09 |
| Downloaded from | https://github.com/datasets/oil-prices (`data/brent-daily.csv`) |
| Original source | U.S. Energy Information Administration (EIA), series "Europe Brent Spot Price FOB" |
| License | Data package: Public Domain Dedication and License v1.0 (PDDL). EIA data are U.S. government works in the public domain. |

The file is committed as a fixed snapshot so that every result in this
repository can be reproduced exactly, even after the upstream file is updated.

`scripts/download_data.py` downloads the current upstream file to a separate
path and prints its SHA-256. Replacing the snapshot changes the Brent-based
results, so record any replacement in `docs/experiment_log.md`.
