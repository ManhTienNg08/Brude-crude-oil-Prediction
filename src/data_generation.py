"""Semi-synthetic data: the regression setting of Liang, Zhu & Barber (2026, Section 5.1)
with the hold-out/test noise replaced by temporally dependent sequences.

    Y_t = X_t' theta + sigma * e_t,   X_t ~ N(0, I_300) independent over t,

theta_j = 1 when j is a multiple of 20 (15 non-zero entries; formula taken from
simulations_residual.py). Every noise sequence e_t is scaled to marginal variance 1, so
changing the type of dependence never changes the size of the noise.

Noise processes (names used throughout the code and results):
    iid            N(0, 1), independent
    ar<phi>        stationary AR(1): e_t = phi e_{t-1} + sqrt(1 - phi^2) z_t, e_0 = z_0
    brent_ret      201 consecutive standardized Brent daily log-returns
    brent_ret_iid  201 standardized Brent log-returns drawn independently (same marginal,
                   no time order): the exchangeable control for brent_ret
    brent_dev      201 consecutive standardized Brent price deviations

The training noise is always independent N(0, 1); training and hold-out never share noise.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from .candidate_models import draw_feature_subsets


def sparse_theta(n_features: int = 300) -> np.ndarray:
    """theta_j = max(0, (j - 1) mod 20 - 18) for j = 1..d, as in the official simulation code."""
    return np.array([max(0, (j - 1) % 20 - 18) for j in range(1, n_features + 1)], dtype=float)


def subset_size(n_features: int, fraction: float) -> int:
    return math.ceil(Fraction(n_features) * Fraction(str(fraction)))


def ar1_from_innovations(z: np.ndarray, phi: float) -> np.ndarray:
    """Stationary AR(1) with unit marginal variance driven by standard normal innovations z."""
    if not -1 < phi < 1:
        raise ValueError("phi must lie in (-1, 1) for a stationary AR(1).")
    e = np.empty_like(z, dtype=float)
    e[0] = z[0]
    scale = math.sqrt(1 - phi * phi)
    for t in range(1, len(z)):
        e[t] = phi * e[t - 1] + scale * z[t]
    return e


@dataclass
class ReplicationDraws:
    X_train: np.ndarray
    z_train: np.ndarray
    subsets: np.ndarray
    X_holdout: np.ndarray  # n_holdout + 1 rows; the last row is the test point
    z_holdout: np.ndarray
    start_ret: int
    start_dev: int
    iid_index: np.ndarray


def draw_replication(
    seed: np.random.SeedSequence,
    n_features: int,
    n_train: int,
    n_holdout: int,
    n_models: int,
    features_per_model: int,
    n_returns: int,
    n_deviations: int,
) -> ReplicationDraws:
    """All random draws of one replication, always in the same order.

    Every draw is made whatever the configuration asks for, so a replication's data do not
    depend on which processes or noise levels a run reports.
    """
    g = np.random.default_rng(seed)
    X_train = g.standard_normal((n_train, n_features))
    z_train = g.standard_normal(n_train)
    subsets = draw_feature_subsets(g, n_features, features_per_model, n_models)
    X_holdout = g.standard_normal((n_holdout + 1, n_features))
    z_holdout = g.standard_normal(n_holdout + 1)
    start_ret = int(g.integers(0, n_returns - n_holdout))
    start_dev = int(g.integers(0, n_deviations - n_holdout))
    iid_index = g.integers(0, n_returns, n_holdout + 1)
    return ReplicationDraws(X_train, z_train, subsets, X_holdout, z_holdout, start_ret, start_dev, iid_index)


def noise_sequences(
    draws: ReplicationDraws, phis, returns_std: np.ndarray, deviations_std: np.ndarray
) -> dict[str, np.ndarray]:
    """Hold-out + test noise sequences (length n_holdout + 1) for every process."""
    m = len(draws.z_holdout)
    out = {"iid": draws.z_holdout}
    for phi in phis:
        out[f"ar{phi}"] = ar1_from_innovations(draws.z_holdout, phi)
    out["brent_ret"] = returns_std[draws.start_ret:draws.start_ret + m]
    out["brent_ret_iid"] = returns_std[draws.iid_index]
    out["brent_dev"] = deviations_std[draws.start_dev:draws.start_dev + m]
    return out
