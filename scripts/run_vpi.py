"""Run the VPI forecasting re-evaluation (E1 price levels, E2 log-returns) and save results.

Outputs:
    results/summaries/<name>/table_vpi_levels.csv          one row per seed, then mean and SD
    results/summaries/<name>/table_vpi_returns.csv         one row per seed, then mean and SD
    results/summaries/<name>/run_info.json                 configuration, versions, run times
    results/raw/<name>/forecasts_levels.csv, forecasts_returns.csv   (git-ignored)
    results/figures/<name>/fig5_vpi_test_window.{png,pdf}
    results/figures/<name>/fig6_vpi_returns_cumulative.{png,pdf}

Usage:
    pip install -r requirements-vpi.txt
    python scripts/run_vpi.py --config configs/vpi.yaml
    python scripts/run_vpi.py --config configs/vpi.yaml --seeds 6 7 --name vpi_check
"""
from __future__ import annotations

import argparse
import json
import pathlib
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

from src.forecasting import LSTMConfig, run_levels, run_returns, seed_summary  # noqa: E402
from src.real_data import load_brent  # noqa: E402

COLORS = {"actual": "#222222", "naive": "#c8552b", "lstm": "#1f4e9c"}


def with_summary(scores: pd.DataFrame) -> pd.DataFrame:
    """Per-seed rows followed by a 'mean' row and an 'sd' row across seeds."""
    num = scores.drop(columns=["seed"])
    mean = num.mean().to_frame().T.assign(seed="mean")
    sd = num.std(ddof=1).to_frame().T.assign(seed="sd")
    return pd.concat([scores.astype({"seed": object}), mean, sd], ignore_index=True)


def fig5_test_window(fc: pd.DataFrame):
    """Actual price, naive forecast and the LSTM forecast (mean over seeds) on the test window."""
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates

    g = fc.groupby("Date", as_index=False).agg(actual=("actual", "first"), naive=("naive", "first"), lstm=("lstm", "mean"))
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.plot(g["Date"], g["actual"], color=COLORS["actual"], lw=1.4, label="Actual price")
    ax.plot(g["Date"], g["naive"], color=COLORS["naive"], lw=1.0, ls="--", label="Naive (previous day's price)")
    ax.plot(g["Date"], g["lstm"], color=COLORS["lstm"], lw=1.0, label=f"LSTM (mean of {fc['seed'].nunique()} seeds)")
    ax.set_ylabel("Brent price (USD per barrel)")
    ax.set_title("One-step forecasts on the test window, June to August 2023")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b %Y"))
    ax.legend(loc="upper left")
    ax.margins(x=0.01, y=0.08)
    return fig


def fig6_cumulative(fc: pd.DataFrame):
    """Cumulative squared-error difference, zero forecast minus LSTM: rises when the LSTM is better."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    for seed, g in fc.groupby("seed"):
        gain = np.cumsum(g["actual"].to_numpy() ** 2 - (g["actual"] - g["lstm"]).to_numpy() ** 2)
        ax.plot(g["Date"], gain, color=COLORS["lstm"], lw=0.8, alpha=0.55)
    ax.axhline(0, color="#8c8c8c", lw=0.8)
    ax.set_ylabel("Cumulative squared error,\nzero forecast minus LSTM")
    ax.set_title(f"Rolling-origin log-return forecasts, one line per seed (n = {fc['seed'].nunique()})")
    ax.annotate("above 0: LSTM more accurate than zero return", xy=(0.99, 0.04), xycoords="axes fraction",
                ha="right", va="bottom", fontsize=plt.rcParams["legend.fontsize"], color="#555555")
    ax.margins(x=0.01, y=0.08)
    return fig


def git_commit() -> str:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True)
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out.stdout.strip() + (" (with uncommitted changes)" if dirty else "")
    except Exception:  # noqa: BLE001
        return "unknown"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", required=True)
    parser.add_argument("--seeds", type=int, nargs="*", help="override the seeds in the config")
    parser.add_argument("--name", help="override the run name (output folder)")
    parser.add_argument("--skip-returns", action="store_true", help="run E1 only")
    args = parser.parse_args()

    import torch
    from src import visualization  # noqa: F401  sets the repository's figure style
    from src.visualization import _save

    cfg = yaml.safe_load(open(ROOT / args.config, encoding="utf-8"))
    name = args.name or cfg["name"]
    seeds = args.seeds or cfg["seeds"]
    lstm = LSTMConfig(**cfg["lstm"])
    h = int(cfg["dm"]["horizon"])
    df = load_brent()

    summ = ROOT / "results" / "summaries" / name
    raw = ROOT / "results" / "raw" / name
    figs = ROOT / "results" / "figures" / name
    for p in (summ, raw, figs):
        p.mkdir(parents=True, exist_ok=True)

    times = {}
    t0 = time.time()
    lv, lv_fc = run_levels(df, cfg["levels"], lstm, seeds, h=h)
    times["levels_s"] = round(time.time() - t0, 1)
    with_summary(lv).to_csv(summ / "table_vpi_levels.csv", index=False)
    lv_fc.to_csv(raw / "forecasts_levels.csv", index=False)
    _save(fig5_test_window(lv_fc), figs, "fig5_vpi_test_window")
    print(seed_summary(lv).to_string(index=False))

    if not args.skip_returns:
        t0 = time.time()
        rt, rt_fc = run_returns(df, cfg["returns"], lstm, seeds, h=h)
        times["returns_s"] = round(time.time() - t0, 1)
        with_summary(rt).to_csv(summ / "table_vpi_returns.csv", index=False)
        rt_fc.to_csv(raw / "forecasts_returns.csv", index=False)
        _save(fig6_cumulative(rt_fc), figs, "fig6_vpi_returns_cumulative")
        print(seed_summary(rt).to_string(index=False))

    info = {
        "config": cfg, "seeds": seeds, "run_name": name, "git_commit": git_commit(),
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
        "torch": torch.__version__, "torch_threads": torch.get_num_threads(), "run_times": times,
    }
    (summ / "run_info.json").write_text(json.dumps(info, indent=2, default=str), encoding="utf-8")
    print(f"results written to {summ.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
