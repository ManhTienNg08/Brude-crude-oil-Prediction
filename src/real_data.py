"""Brent crude oil data: loading, derived series and the rolling-window design.

Two series derived from the daily Brent price serve as sources of temporal dependence:
    * daily log-return in percent (almost no autocorrelation in the mean, strong
      volatility clustering);
    * log price minus its trailing 250-day mean ("price deviation"; lag-1
      autocorrelation about 0.99).

The rolling-window design (scenarios V4 and V5) forecasts the Brent series itself from
its own lags: in each window, 300 days train the candidate models, the next 200 days are
the hold-out set, and the following day is the test point.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from .candidate_models import fit_ridge_subsets, predict_subsets
from .conformal_methods import all_methods

DATA_PATH = pathlib.Path(__file__).resolve().parents[1] / "data" / "brent-daily.csv"


def load_brent(path: pathlib.Path | str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Date"])
    if df["Price"].isna().any() or (df["Price"] <= 0).any():
        raise ValueError("Brent prices must be positive and non-missing.")
    if not df["Date"].is_monotonic_increasing or df["Date"].duplicated().any():
        raise ValueError("Dates must be strictly increasing.")
    return df


def log_returns_pct(prices: np.ndarray) -> np.ndarray:
    return 100 * np.diff(np.log(np.asarray(prices, dtype=float)))


def price_deviation(prices: np.ndarray, window: int = 250) -> np.ndarray:
    """log P_t minus the mean of log P over the previous `window` days (first `window` days dropped)."""
    logp = pd.Series(np.log(np.asarray(prices, dtype=float)))
    return (logp - logp.rolling(window).mean().shift(1)).dropna().to_numpy()


def standardize(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    return (x - x.mean()) / x.std()


def autocorrelation(x: np.ndarray, lags) -> np.ndarray:
    x = np.asarray(x, dtype=float) - np.mean(x)
    v = (x * x).mean()
    return np.array([(x[lag:] * x[:-lag]).mean() / v for lag in lags])


def lag_design(y: np.ndarray, n_lags: int) -> tuple[np.ndarray, np.ndarray]:
    """Rows t = n_lags, ..., T-1: features (y_{t-1}, ..., y_{t-n_lags}), target y_t."""
    y = np.asarray(y, dtype=float)
    T = len(y)
    X = np.stack([y[n_lags - lag:T - lag] for lag in range(1, n_lags + 1)], axis=1)
    return X, y[n_lags:]


def lag_subsets(master_seed: int, n_lags: int, lags_per_model: int, n_models: int) -> np.ndarray:
    """Fixed list of lag subsets, one independent stream per model (model 0 is the fixed-model reference)."""
    return np.stack([
        np.random.default_rng([master_seed, 7, j]).choice(n_lags, lags_per_model, replace=False)
        for j in range(n_models)
    ])


def rolling_window_experiment(
    y: np.ndarray,
    subsets: np.ndarray,
    n_lags: int,
    n_train: int,
    n_holdout: int,
    alpha: float,
    ridge_lambda: float,
    candidate_counts=(5, 50),
    max_windows: int | None = None,
) -> pd.DataFrame:
    """Slide a (train, hold-out, test) window one day at a time over the series y.

    Window `start` trains on lag-design rows [start, start + n_train), uses the next
    n_holdout rows as the hold-out set, and the row after that as the test point.
    """
    if subsets.max() >= n_lags:
        raise ValueError("A lag subset refers to a lag beyond n_lags.")
    X_all, Y_all = lag_design(y, n_lags)
    n_windows = len(Y_all) - (n_train + n_holdout)
    if max_windows is not None:
        n_windows = min(n_windows, max_windows)
    rows = []
    for start in range(n_windows):
        train = slice(start, start + n_train)
        coef, icpt = fit_ridge_subsets(X_all[train], Y_all[train], subsets, ridge_lambda)
        block = slice(start + n_train, start + n_train + n_holdout + 1)
        F = predict_subsets(X_all[block], subsets, coef, icpt)
        yy = Y_all[block]
        scores = np.abs(yy[:n_holdout, None] - F[:n_holdout])
        for K in candidate_counts:
            rec = all_methods(scores[:, :K], F[n_holdout, :K], yy[n_holdout], alpha)
            rows.append({"window": start, "K": K, **rec})
    return pd.DataFrame(rows)


def shuffled_controls(log_returns: np.ndarray, first_price: float, master_seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Time-order controls for the rolling-window design.

    Returns the log-returns in a random order (same values, temporal order destroyed) and
    the price path rebuilt from those shuffled returns, starting at `first_price`.
    """
    shuffled = np.random.default_rng([master_seed, 99]).permutation(log_returns)
    price_path = first_price * np.exp(np.concatenate([[0.0], np.cumsum(shuffled / 100)]))
    return shuffled, price_path
