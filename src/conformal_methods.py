"""Conformal prediction methods compared in this study.

All methods use the absolute residual score S_j(x, y) = |y - f_j(x)| of K pretrained
candidate models f_1, ..., f_K, computed on n hold-out points kept in time order.

References (Liang, Zhu & Barber, 2026, "Conformal Prediction After Data-Dependent Model
Selection", JASA):
    Section 2.1    split conformal quantile, rank k = ceil((n + 1)(1 - alpha))
    Section 2.3    YK-baseline (here "naive") and YK-split
    Section 3.1.1  ModSel-CP for residual scores (union-of-intervals form)

Conventions, checked against the official implementation (mtds_func_residual.py):
    * ties in model selection go to the smallest model index (numpy.argmin);
    * a point on the boundary of an interval is covered (|y - f| <= radius);
    * when k > n the split-conformal set is the whole real line (radius = inf).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np


def conformal_rank(n: int, alpha: float) -> int:
    """Rank k = ceil((n + 1)(1 - alpha)) of the split-conformal quantile.

    Exact rational arithmetic avoids a floating-point ceiling error, e.g. when
    (n + 1)(1 - alpha) is an integer that floats represent as 180.99999999.
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    if not 0 < alpha < 1:
        raise ValueError("alpha must lie in (0, 1)")
    return math.ceil(Fraction(n + 1) * (1 - Fraction(str(alpha))))


def order_statistic(scores: np.ndarray, k: int) -> np.ndarray:
    """k-th smallest value along axis 0 (1-based); +inf if k > n and -inf if k < 1."""
    scores = np.asarray(scores, dtype=float)
    n = scores.shape[0]
    shape = scores.shape[1:]
    if k > n:
        return np.full(shape, np.inf) if shape else np.inf
    if k < 1:
        return np.full(shape, -np.inf) if shape else -np.inf
    return np.partition(scores, k - 1, axis=0)[k - 1]


def union_of_intervals(centers: np.ndarray, radius: float) -> tuple[float, float, int]:
    """Measure of the union of [c - radius, c + radius] over all centers.

    Returns (total length, length of the enclosing interval, number of disjoint pieces).
    """
    c = np.sort(np.asarray(centers, dtype=float).ravel())
    if not np.isfinite(radius):
        return np.inf, np.inf, 1
    gaps = np.diff(c)
    total = 2 * radius + np.minimum(gaps, 2 * radius).sum()
    enclosing = (c[-1] - c[0]) + 2 * radius
    pieces = 1 + int((gaps > 2 * radius).sum())
    return float(total), float(enclosing), pieces


@dataclass(frozen=True)
class IntervalResult:
    covered: bool
    width: float
    selected: int  # index of the model whose interval is reported


@dataclass(frozen=True)
class UnionResult:
    covered: bool
    width: float  # exact total length of the union
    enclosing_width: float
    n_pieces: int
    n_models: int  # size of the retained model set M


def naive_selection(scores: np.ndarray, f_test: np.ndarray, y_test: float, alpha: float) -> IntervalResult:
    """YK-baseline: select the model with the smallest quantile and reuse the same data to calibrate."""
    n = scores.shape[0]
    q = order_statistic(scores, conformal_rank(n, alpha))
    j = int(np.argmin(q))
    radius = float(q[j])
    return IntervalResult(bool(abs(y_test - f_test[j]) <= radius), 2 * radius, j)


def split_selection(
    scores: np.ndarray, f_test: np.ndarray, y_test: float, alpha: float, selection_fraction: float = 0.5
) -> IntervalResult:
    """YK-split: the first ceil(n * fraction) points select, the remaining points calibrate."""
    n = scores.shape[0]
    n1 = math.ceil(n * selection_fraction)
    n2 = n - n1
    q_select = order_statistic(scores[:n1], conformal_rank(n1, alpha))
    j = int(np.argmin(q_select))
    radius = float(order_statistic(scores[n1:, j], conformal_rank(n2, alpha)))
    return IntervalResult(bool(abs(y_test - f_test[j]) <= radius), 2 * radius, j)


def modsel_cp(scores: np.ndarray, f_test: np.ndarray, y_test: float, alpha: float) -> UnionResult:
    """ModSel-CP for residual scores (Liang, Zhu & Barber 2026, Section 3.1.1).

    u = min_j S_{j,(k)}; M = {j : S_{j,(k-1)} <= u}; the set is the union over j in M of
    [f_j(x) - u, f_j(x) + u].
    """
    n = scores.shape[0]
    k = conformal_rank(n, alpha)
    q_k = order_statistic(scores, k)
    q_km1 = order_statistic(scores, k - 1)
    u = float(np.min(q_k))
    retained = np.flatnonzero(q_km1 <= u)
    centers = f_test[retained]
    covered = bool(np.min(np.abs(centers - y_test)) <= u)
    total, enclosing, pieces = union_of_intervals(centers, u)
    return UnionResult(covered, total, enclosing, pieces, int(retained.size))


def fixed_model(scores: np.ndarray, f_test: np.ndarray, y_test: float, alpha: float, index: int = 0) -> IntervalResult:
    """Ordinary split conformal with a model designated before seeing any hold-out data."""
    n = scores.shape[0]
    radius = float(order_statistic(scores[:, index], conformal_rank(n, alpha)))
    return IntervalResult(bool(abs(y_test - f_test[index]) <= radius), 2 * radius, index)


def all_methods(
    scores: np.ndarray, f_test: np.ndarray, y_test: float, alpha: float, fixed_index: int = 0
) -> dict[str, float]:
    """Run the four methods on one hold-out set and return a flat record."""
    a = naive_selection(scores, f_test, y_test, alpha)
    b = split_selection(scores, f_test, y_test, alpha)
    c = modsel_cp(scores, f_test, y_test, alpha)
    d = fixed_model(scores, f_test, y_test, alpha, fixed_index)
    return {
        "cov_naive": float(a.covered), "w_naive": a.width, "sel_naive": a.selected,
        "cov_split": float(b.covered), "w_split": b.width, "sel_split": b.selected,
        "cov_modsel": float(c.covered), "w_modsel": c.width, "encl_modsel": c.enclosing_width,
        "pieces_modsel": c.n_pieces, "nM_modsel": c.n_models,
        "cov_fixed": float(d.covered), "w_fixed": d.width,
    }


METHODS = ("naive", "split", "modsel", "fixed")
METHOD_LABELS = {
    "naive": "Naive (YK-baseline)",
    "split": "Split selection (YK-split)",
    "modsel": "ModSel-CP",
    "fixed": "Fixed model",
}
