"""Monte Carlo and rolling-window experiments.

Semi-synthetic design (scenarios V1-V3 and the AR(1) grid): within one replication the
training set, the 50 candidate models, the hold-out covariates and the test covariates are
shared by every method, noise process, noise level and K. Only the hold-out/test noise
sequence changes between processes, so differences between processes are paired.

Replication r uses the seed SeedSequence(master_seed, spawn_key=(r,)), which equals
SeedSequence(master_seed).spawn(R)[r]. Results therefore do not depend on R, chunking or
the number of parallel workers.
"""
from __future__ import annotations

import json
import os
import pathlib
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import yaml

from .candidate_models import fit_ridge_subsets, predict_subsets
from .conformal_methods import all_methods
from .data_generation import draw_replication, noise_sequences, sparse_theta, subset_size
from .real_data import (
    lag_subsets,
    load_brent,
    log_returns_pct,
    price_deviation,
    rolling_window_experiment,
    shuffled_controls,
    standardize,
)

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_config(path: str | os.PathLike) -> dict:
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def brent_noise_sources(cfg: dict) -> tuple[np.ndarray, np.ndarray]:
    prices = load_brent()["Price"].to_numpy()
    returns = log_returns_pct(prices)
    deviations = price_deviation(prices, cfg["brent"]["deviation_window"])
    return standardize(returns), standardize(deviations)


def replication_seed(master_seed: int, rep: int) -> np.random.SeedSequence:
    return np.random.SeedSequence(master_seed, spawn_key=(rep,))


def replication_records(rep: int, cfg: dict, returns_std: np.ndarray, deviations_std: np.ndarray) -> list[dict]:
    s = cfg["semisynthetic"]
    d = s["n_features"]
    n = s["n_holdout"]
    theta = sparse_theta(d)
    draws = draw_replication(
        replication_seed(cfg["master_seed"], rep), d, s["n_train"], n, s["max_models"],
        subset_size(d, s["feature_fraction"]), len(returns_std), len(deviations_std),
    )
    noise = noise_sequences(draws, s["ar1_phis"], returns_std, deviations_std)
    signal = draws.X_holdout @ theta
    records = []
    for level, sigma in s["noise_levels"].items():
        y_train = draws.X_train @ theta + sigma * draws.z_train
        coef, icpt = fit_ridge_subsets(draws.X_train, y_train, draws.subsets, s["ridge_lambda"])
        F = predict_subsets(draws.X_holdout, draws.subsets, coef, icpt)  # (n + 1, max_models)
        for process in s["processes"]:
            y = signal + sigma * noise[process]
            scores = np.abs(y[:n, None] - F[:n])
            for K in cfg["candidate_counts"]:
                rec = all_methods(scores[:, :K], F[n, :K], y[n], cfg["alpha"], cfg["fixed_model_index"])
                records.append({"rep": rep, "noise_level": level, "process": process, "K": K, **rec})
    return records


def _chunk(lo: int, hi: int, cfg: dict, returns_std: np.ndarray, deviations_std: np.ndarray) -> pd.DataFrame:
    rows = []
    for rep in range(lo, hi):
        rows.extend(replication_records(rep, cfg, returns_std, deviations_std))
    return pd.DataFrame(rows)


def run_semisynthetic(cfg: dict, out_dir: pathlib.Path, n_jobs: int = 1, replications: int | None = None) -> pd.DataFrame:
    """Run (or resume) the semi-synthetic Monte Carlo, saving one file per chunk."""
    from joblib import Parallel, delayed

    s = cfg["semisynthetic"]
    R = replications or s["replications"]
    size = s.get("chunk_size", 500)
    returns_std, deviations_std = brent_noise_sources(cfg)
    chunk_dir = out_dir / "semisynthetic_chunks"
    chunk_dir.mkdir(parents=True, exist_ok=True)
    todo = [(lo, min(lo + size, R)) for lo in range(0, R, size)
            if not (chunk_dir / f"reps_{lo:06d}_{min(lo + size, R):06d}.csv.gz").exists()]
    print(f"semi-synthetic: {R} replications, {len(todo)} chunk(s) to run, n_jobs={n_jobs}")

    def work(lo: int, hi: int) -> None:
        df = _chunk(lo, hi, cfg, returns_std, deviations_std)
        final = chunk_dir / f"reps_{lo:06d}_{hi:06d}.csv.gz"
        tmp = final.with_suffix(".tmp")
        df.to_csv(tmp, index=False, compression="gzip")
        tmp.replace(final)  # atomic: an interrupted chunk never looks complete

    Parallel(n_jobs=n_jobs)(delayed(work)(lo, hi) for lo, hi in todo)
    files = sorted(chunk_dir.glob("reps_*.csv.gz"))
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df = df[df["rep"] < R].sort_values(["rep", "noise_level", "process", "K"], kind="stable").reset_index(drop=True)
    if df["rep"].nunique() != R:
        raise RuntimeError("Some replications are missing; delete the chunk folder and run again.")
    return df


def run_real(cfg: dict, max_windows: int | None = None) -> pd.DataFrame:
    """Rolling-window designs on the Brent series itself (scenarios V4, V5 and controls)."""
    r = cfg["real_data"]
    max_windows = max_windows or r.get("max_windows")
    prices = load_brent()["Price"].to_numpy()
    returns = log_returns_pct(prices)
    returns_shuffled, prices_shuffled = shuffled_controls(returns, prices[0], cfg["master_seed"])
    series = {"ret": returns, "ret_shuffled": returns_shuffled, "price": prices, "price_shuffled_returns": prices_shuffled}
    subsets = lag_subsets(cfg["master_seed"], r["n_lags"], r["lags_per_model"], r["max_models"])
    frames = []
    for design in r["designs"]:
        df = rolling_window_experiment(series[design], subsets, r["n_lags"], r["n_train"], r["n_holdout"],
                                       cfg["alpha"], r["ridge_lambda"], cfg["candidate_counts"], max_windows)
        df.insert(0, "design", design)
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def environment_info() -> dict:
    import joblib, matplotlib, scipy  # noqa: E401

    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        commit, dirty = None, None
    return {
        "git_commit": commit, "git_dirty": dirty, "python": sys.version.split()[0], "platform": platform.platform(),
        "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__,
        "matplotlib": matplotlib.__version__, "joblib": joblib.__version__, "pyyaml": yaml.__version__,
    }


def run(config_path: str | os.PathLike, n_jobs: int = 1, replications: int | None = None,
        max_windows: int | None = None, out_root: pathlib.Path = ROOT / "results" / "raw") -> pathlib.Path:
    cfg = load_config(config_path)
    out_dir = out_root / cfg["name"]
    out_dir.mkdir(parents=True, exist_ok=True)
    info = {"config_file": str(pathlib.Path(config_path)), "config": cfg, "started_utc": datetime.now(timezone.utc).isoformat(),
            "n_jobs": n_jobs, "replications_override": replications, "max_windows_override": max_windows, **environment_info()}
    t0 = time.time()
    if cfg.get("semisynthetic", {}).get("enabled", False):
        df = run_semisynthetic(cfg, out_dir, n_jobs, replications)
        df.to_csv(out_dir / "semisynthetic.csv.gz", index=False, compression="gzip")
        info["semisynthetic_seconds"] = round(time.time() - t0, 1)
        info["semisynthetic_replications"] = int(df["rep"].nunique())
    t1 = time.time()
    if cfg.get("real_data", {}).get("enabled", False):
        real = run_real(cfg, max_windows)
        real.to_csv(out_dir / "real_windows.csv.gz", index=False, compression="gzip")
        info["real_data_seconds"] = round(time.time() - t1, 1)
        info["real_data_windows"] = {d: int(g["window"].nunique()) for d, g in real.groupby("design")}
    info["finished_utc"] = datetime.now(timezone.utc).isoformat()
    (out_dir / "run_info.json").write_text(json.dumps(info, indent=2, default=str), encoding="utf-8")
    return out_dir
