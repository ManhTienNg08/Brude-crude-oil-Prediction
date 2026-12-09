"""Summaries of replication-level results.

Coverage is empirical marginal coverage: the share of replications (or rolling windows)
whose prediction set contains the test response. Monte Carlo standard errors:
    * one method, independent replications:   sqrt(p (1 - p) / R)  (sample sd / sqrt(R));
    * paired difference D_r = C_{r,A} - C_{r,B}: sd(D_r) / sqrt(R);
    * rolling windows (overlapping, so dependent): circular block bootstrap.
All coverage numbers are reported in percent and differences in percentage points.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .conformal_methods import METHODS

SCENARIOS = {  # semi-synthetic scenarios: (noise level, process)
    "V1": ("snr_original", "brent_ret"),
    "V2": ("snr_1", "brent_ret"),
    "V3": ("snr_1", "brent_dev"),
}
REAL_SCENARIOS = {"V4": "ret", "V5": "price"}


def mean_se(x) -> tuple[float, float]:
    x = np.asarray(x, dtype=float)
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def block_bootstrap_se(x, n_boot: int = 2000, block: int = 250, seed: int = 11) -> float:
    """Standard error of the mean of a dependent sequence by the circular block bootstrap."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    g = np.random.default_rng(seed)
    n_blocks = int(np.ceil(n / block))
    starts = g.integers(0, n, (n_boot, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n
    return float(x[idx.reshape(n_boot, -1)[:, :n]].mean(axis=1).std(ddof=1))


def width_summary(w) -> dict:
    w = np.asarray(w, dtype=float)
    finite = np.isfinite(w)
    wf = w[finite]
    return {
        "width_mean": float(wf.mean()) if wf.size else np.nan,
        "width_median": float(np.median(wf)) if wf.size else np.nan,
        "width_sd": float(wf.std(ddof=1)) if wf.size > 1 else np.nan,
        "width_q05": float(np.quantile(wf, 0.05)) if wf.size else np.nan,
        "width_q95": float(np.quantile(wf, 0.95)) if wf.size else np.nan,
        "infinite_width_pct": float(100 * (~finite).mean()),
    }


def coverage_table(df: pd.DataFrame, keys: list[str], se: str = "iid", order_col: str | None = None,
                   nominal: float = 90.0) -> pd.DataFrame:
    """Table 1: one row per group and method."""
    rows = []
    for key, g in df.groupby(keys, sort=False):
        key = key if isinstance(key, tuple) else (key,)
        if order_col:
            g = g.sort_values(order_col)
        for m in METHODS:
            c = g[f"cov_{m}"].to_numpy()
            cov = 100 * c.mean()
            s = 100 * (c.std(ddof=1) / np.sqrt(len(c)) if se == "iid" else block_bootstrap_se(c))
            rows.append({**dict(zip(keys, key)), "method": m, "n": len(c), "coverage": cov, "se": s,
                         "ci_low": cov - 1.96 * s, "ci_high": cov + 1.96 * s, "signed_error": cov - nominal,
                         "undercoverage": max(0.0, nominal - cov), **width_summary(g[f"w_{m}"])})
    return pd.DataFrame(rows)


def wide_by_rep(df: pd.DataFrame) -> pd.DataFrame:
    cols = [f"cov_{m}" for m in METHODS] + [f"w_{m}" for m in METHODS]
    return df.pivot_table(index="rep", columns=["noise_level", "process", "K"], values=cols)


def _diff(a, b) -> tuple[float, float]:
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    return 100 * d.mean(), 100 * d.std(ddof=1) / np.sqrt(len(d))


def dependence_shift_table(wide: pd.DataFrame, reference: str = "iid") -> pd.DataFrame:
    """Paired coverage shift of each process relative to a reference process (same reps)."""
    rows = []
    levels = wide.columns.get_level_values("noise_level").unique()
    procs = wide.columns.get_level_values("process").unique()
    Ks = wide.columns.get_level_values("K").unique()
    for lv in levels:
        for p in procs:
            if p == reference:
                continue
            for K in Ks:
                for m in METHODS:
                    est, se = _diff(wide[(f"cov_{m}", lv, p, K)], wide[(f"cov_{m}", lv, reference, K)])
                    rows.append({"noise_level": lv, "process": p, "reference": reference, "K": K, "method": m,
                                 "coverage_shift_pp": est, "paired_se": se, "ci_low": est - 1.96 * se, "ci_high": est + 1.96 * se})
    return pd.DataFrame(rows)


def method_comparison_table(wide: pd.DataFrame, target: str = "modsel") -> pd.DataFrame:
    """Table 2: paired coverage and width differences, target minus each other method."""
    rows = []
    for (lv, p, K) in wide[f"cov_{target}"].columns:
        for other in [m for m in METHODS if m != target]:
            est, se = _diff(wide[(f"cov_{target}", lv, p, K)], wide[(f"cov_{other}", lv, p, K)])
            dw = wide[(f"w_{target}", lv, p, K)] - wide[(f"w_{other}", lv, p, K)]
            dw = dw[np.isfinite(dw)]
            rows.append({"noise_level": lv, "process": p, "K": K, "comparison": f"{target} - {other}",
                         "coverage_diff_pp": est, "paired_se": se, "ci_low": est - 1.96 * se, "ci_high": est + 1.96 * se,
                         "width_diff_mean": float(dw.mean()), "width_diff_se": float(dw.std(ddof=1) / np.sqrt(len(dw)))})
    return pd.DataFrame(rows)


def interaction_table(wide: pd.DataFrame, small_K: int = 5, large_K: int = 50, reference: str = "iid") -> pd.DataFrame:
    """Table 3: Delta_K = cov(K large) - cov(K small), and its change relative to the reference process."""
    rows = []
    levels = wide.columns.get_level_values("noise_level").unique()
    procs = wide.columns.get_level_values("process").unique()
    for lv in levels:
        for m in ("naive", "split", "modsel"):
            base = wide[(f"cov_{m}", lv, reference, large_K)] - wide[(f"cov_{m}", lv, reference, small_K)]
            for p in procs:
                dk = wide[(f"cov_{m}", lv, p, large_K)] - wide[(f"cov_{m}", lv, p, small_K)]
                est, se = _diff(dk, 0 * dk)
                row = {"noise_level": lv, "method": m, "process": p,
                       f"coverage_K{small_K}": 100 * wide[(f"cov_{m}", lv, p, small_K)].mean(),
                       f"coverage_K{large_K}": 100 * wide[(f"cov_{m}", lv, p, large_K)].mean(),
                       "delta_K_pp": est, "delta_K_se": se}
                if p != reference:
                    ie, ise = _diff(dk, base)
                    row.update({"interaction_pp": ie, "interaction_se": ise})
                rows.append(row)
    return pd.DataFrame(rows)


def real_method_comparisons(real: pd.DataFrame, target: str = "modsel") -> pd.DataFrame:
    rows = []
    for (design, K), g in real.groupby(["design", "K"], sort=False):
        g = g.sort_values("window")
        for other in [m for m in METHODS if m != target]:
            d = (g[f"cov_{target}"] - g[f"cov_{other}"]).to_numpy()
            est, se = 100 * d.mean(), 100 * block_bootstrap_se(d)
            rows.append({"design": design, "K": K, "comparison": f"{target} - {other}", "coverage_diff_pp": est,
                         "block_bootstrap_se": se, "width_diff_mean": float((g[f"w_{target}"] - g[f"w_{other}"]).mean())})
    return pd.DataFrame(rows)


def real_K_effect(real: pd.DataFrame, small_K: int = 5, large_K: int = 50) -> pd.DataFrame:
    rows = []
    for design, g in real.groupby("design", sort=False):
        a = g[g.K == small_K].sort_values("window").reset_index(drop=True)
        b = g[g.K == large_K].sort_values("window").reset_index(drop=True)
        for m in ("naive", "split", "modsel"):
            d = (b[f"cov_{m}"] - a[f"cov_{m}"]).to_numpy()
            rows.append({"design": design, "method": m, "delta_K_pp": 100 * d.mean(), "block_bootstrap_se": 100 * block_bootstrap_se(d)})
    return pd.DataFrame(rows)


def coverage_by_era(real: pd.DataFrame, test_dates: pd.Series, design: str = "ret", K: int = 50,
                    bins=(1988, 1999, 2007, 2009, 2019, 2021, 2027),
                    labels=("1989-99", "2000-07", "2008-09", "2010-19", "2020-21", "2022-26")) -> pd.DataFrame:
    g = real[(real.design == design) & (real.K == K)].sort_values("window").copy()
    g["year"] = pd.DatetimeIndex(test_dates.to_numpy()[g["window"].to_numpy()]).year
    g["era"] = pd.cut(g["year"], list(bins), labels=list(labels))
    out = g.groupby("era", observed=True)[[f"cov_{m}" for m in METHODS]].mean() * 100
    out.insert(0, "windows", g.groupby("era", observed=True).size())
    return out.reset_index()
