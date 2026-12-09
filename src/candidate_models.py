"""Candidate models: ridge regressions on random feature subsets.

Follows simulations_residual.py of the official ModSel-CP code: each model is
sklearn.linear_model.Ridge(alpha=0.1) with an unpenalised intercept, fitted on
ceil(0.1 * d) randomly chosen features. The closed form below solves all K
ridge problems at once and matches sklearn to machine precision
(tests/test_candidate_models.py).
"""
from __future__ import annotations

import numpy as np


def draw_feature_subsets(rng: np.random.Generator, n_features: int, subset_size: int, n_models: int) -> np.ndarray:
    """(n_models, subset_size) array of feature indices, one row per candidate model.

    Models are drawn one at a time, so the first 5 rows of a 50-model draw are exactly
    the 5-model candidate set (nested model classes).
    """
    return np.stack([rng.choice(n_features, subset_size, replace=False) for _ in range(n_models)])


def fit_ridge_subsets(X: np.ndarray, y: np.ndarray, subsets: np.ndarray, lam: float) -> tuple[np.ndarray, np.ndarray]:
    """Fit ridge with intercept on X[:, subsets[j]] for every j.

    Returns coef of shape (K, p) and intercept of shape (K,).
    """
    Xs = X[:, subsets]  # (n, K, p)
    x_mean = Xs.mean(axis=0)
    y_mean = y.mean()
    Xc = Xs - x_mean
    gram = np.einsum("nkp,nkq->kpq", Xc, Xc) + lam * np.eye(subsets.shape[1])
    rhs = np.einsum("nkp,n->kp", Xc, y - y_mean)
    coef = np.linalg.solve(gram, rhs[..., None])[..., 0]
    intercept = y_mean - (x_mean * coef).sum(axis=1)
    return coef, intercept


def predict_subsets(X: np.ndarray, subsets: np.ndarray, coef: np.ndarray, intercept: np.ndarray) -> np.ndarray:
    """Predictions of all K models, shape (n, K)."""
    return np.einsum("nkp,kp->nk", X[:, subsets], coef) + intercept
