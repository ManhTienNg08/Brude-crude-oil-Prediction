import numpy as np
import pytest

from src.conformal_methods import (
    all_methods,
    conformal_rank,
    fixed_model,
    modsel_cp,
    naive_selection,
    split_selection,
    union_of_intervals,
)


def random_case(rng, n=200, K=5, spread=1.0):
    F = spread * rng.standard_normal((n + 1, K))
    y = rng.standard_normal(n + 1)
    return np.abs(y[:n, None] - F[:n]), F[n], y[n]


def test_union_of_intervals():
    assert union_of_intervals([0.0, 5.0, 2.0], 1.0) == (6.0, 7.0, 2)
    assert union_of_intervals([0.0, 1.0], 1.0) == (3.0, 3.0, 1)
    assert union_of_intervals([3.0], 0.5) == (1.0, 1.0, 1)
    assert union_of_intervals([0.0, 2.0], 1.0) == (4.0, 4.0, 1)  # touching intervals form one piece


def test_boundary_point_is_covered():
    scores = np.array([[1.0], [2.0], [3.0]] * 10)  # n = 30, k = 28 -> radius 3
    res = naive_selection(scores, np.array([0.0]), 3.0, 0.1)
    assert res.covered and res.width == 6.0


def test_ties_go_to_smallest_index():
    scores = np.ones((50, 3))
    assert naive_selection(scores, np.zeros(3), 0.0, 0.1).selected == 0


def test_modsel_contains_naive_interval():
    """u equals the naive radius and the naive model is in M, so the ModSel-CP set contains the naive interval."""
    rng = np.random.default_rng(3)
    for _ in range(300):
        S, f, y = random_case(rng, n=int(rng.choice([40, 200])), K=int(rng.choice([2, 5, 50])), spread=rng.choice([0.3, 3.0]))
        a, c = naive_selection(S, f, y, 0.1), modsel_cp(S, f, y, 0.1)
        assert c.width >= a.width - 1e-12
        assert c.covered >= a.covered
        assert c.enclosing_width >= c.width - 1e-12


def test_single_model_methods_agree():
    rng = np.random.default_rng(4)
    S, f, y = random_case(rng, K=1)
    a, c, d = naive_selection(S, f, y, 0.1), modsel_cp(S, f, y, 0.1), fixed_model(S, f, y, 0.1)
    assert a.width == d.width == c.width and a.covered == d.covered == c.covered and c.n_models == 1


def test_split_uses_halves():
    rng = np.random.default_rng(5)
    S, f, y = random_case(rng, n=200, K=4)
    res = split_selection(S, f, y, 0.1)
    j = int(np.argmin(np.sort(S[:100], axis=0)[conformal_rank(100, 0.1) - 1]))
    assert res.selected == j
    assert res.width == pytest.approx(2 * np.sort(S[100:, j])[conformal_rank(100, 0.1) - 1])


def test_all_methods_record_keys():
    rng = np.random.default_rng(6)
    rec = all_methods(*random_case(rng), 0.1)
    for m in ("naive", "split", "modsel", "fixed"):
        assert rec[f"cov_{m}"] in (0.0, 1.0) and np.isfinite(rec[f"w_{m}"])


def test_unbounded_when_rank_exceeds_n():
    S = np.abs(np.random.default_rng(7).standard_normal((5, 3)))
    rec = all_methods(S, np.zeros(3), 100.0, 0.1)
    assert rec["w_naive"] == np.inf and rec["cov_naive"] == 1.0
    assert rec["w_modsel"] == np.inf and rec["cov_modsel"] == 1.0
