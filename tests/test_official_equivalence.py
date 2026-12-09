"""Compare src/conformal_methods.py with the official ModSel-CP functions.

Needs the official code: run `python scripts/fetch_official_modselcp.py` first; otherwise skipped.
"""
import importlib.util
import pathlib

import numpy as np
import pytest

from src.conformal_methods import modsel_cp, naive_selection, split_selection

OFFICIAL = pathlib.Path(__file__).resolve().parents[1] / "vendor" / "ModSel-CP" / "mtds_func_residual.py"
pytestmark = pytest.mark.skipif(not OFFICIAL.exists(), reason="run scripts/fetch_official_modselcp.py first")


@pytest.fixture(scope="module")
def official():
    spec = importlib.util.spec_from_file_location("official_mtds_func_residual", OFFICIAL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TableModel:
    """Looks like a fitted model: predict() returns stored predictions for row indices in X[:, 0].

    A single test row returns a float, as a scalar test prediction. With an array of shape (1,)
    the official ModSel_res sorts an (m, 1) array along its last axis, which leaves the interval
    centres unsorted and can misstate the length of a union of disjoint intervals (coverage is
    unaffected); see docs/experiment_log.md.
    """

    def __init__(self, predictions):
        self.p = predictions

    def predict(self, X):
        v = self.p[X[:, 0].astype(int)]
        return float(v[0]) if len(v) == 1 else v


def test_matches_official_on_random_cases(official):
    rng = np.random.default_rng(1)
    for _ in range(600):
        n = int(rng.choice([40, 100, 200]))
        K = int(rng.choice([2, 5, 50]))
        F = rng.choice([0.3, 1.0, 3.0]) * rng.standard_normal((n + 1, K))
        y = rng.standard_normal(n + 1)
        models = [TableModel(F[:, m]) for m in range(K)]
        X_cal, x_test = np.arange(n, dtype=float)[:, None], np.array([[float(n)]])
        S = np.abs(y[:n, None] - F[:n])

        cb, lb, _ = official.YKbaseline_res(models, X_cal, y[:n], x_test, y[n], 0.1)
        a = naive_selection(S, F[n], y[n], 0.1)
        assert (a.covered, a.width) == (bool(cb), pytest.approx(float(lb)))

        cs, ls, _ = official.YKsplit_res(models, X_cal, y[:n], x_test, y[n], 0.1, 0.5)
        b = split_selection(S, F[n], y[n], 0.1)
        assert (b.covered, b.width) == (bool(cs), pytest.approx(float(ls)))

        cm, lm, _, connect, calM = official.ModSel_res(models, X_cal, y[:n], x_test, y[n], 0.1)
        c = modsel_cp(S, F[n], y[n], 0.1)
        assert c.covered == bool(cm) and c.n_models == calM
        assert c.width == pytest.approx(float(np.sum(lm)))
        assert (c.n_pieces == 1) == bool(connect)
