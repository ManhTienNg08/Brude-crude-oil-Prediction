import math

import numpy as np
import pytest

from src.conformal_methods import conformal_rank, order_statistic


@pytest.mark.parametrize("n, k", [(200, 181), (100, 91), (9, 9), (19, 18), (50, 46), (500, 451)])
def test_rank_values(n, k):
    assert conformal_rank(n, 0.1) == k


def test_rank_exceeds_n_gives_unbounded_set():
    assert conformal_rank(5, 0.1) == 6
    assert order_statistic(np.arange(5.0), 6) == np.inf


def test_rank_is_smallest_integer_at_or_above_target():
    """k is the smallest integer >= (n + 1)(1 - alpha), computed without rounding error."""
    from fractions import Fraction

    for alpha in ("0.1", "0.05", "0.2", "0.01"):
        for n in range(1, 2001):
            target = (n + 1) * (1 - Fraction(alpha))
            k = conformal_rank(n, float(alpha))
            assert k >= target and k - 1 < target


def test_order_statistic_matches_sort():
    rng = np.random.default_rng(0)
    s = rng.standard_normal((37, 4))
    for k in (1, 10, 37):
        np.testing.assert_array_equal(order_statistic(s, k), np.sort(s, axis=0)[k - 1])


def test_finite_sample_rank_argument_iid():
    """With exchangeable scores, P(S_{n+1} <= S_(k)) = k / (n + 1) exactly."""
    rng = np.random.default_rng(1)
    n, trials = 200, 40000
    k = conformal_rank(n, 0.1)
    s = np.abs(rng.standard_normal((trials, n + 1)))
    hits = (s[:, n] <= np.sort(s[:, :n], axis=1)[:, k - 1]).mean()
    se = math.sqrt(0.9 * 0.1 / trials)
    assert abs(hits - k / (n + 1)) < 4 * se
