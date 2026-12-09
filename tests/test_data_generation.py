import numpy as np
import pytest

from src.data_generation import ar1_from_innovations, draw_replication, sparse_theta, subset_size


def test_theta_matches_paper():
    theta = sparse_theta(300)
    assert theta.sum() == 15 and set(np.flatnonzero(theta) + 1) == set(range(20, 301, 20))
    assert subset_size(300, 0.1) == 30


@pytest.mark.parametrize("phi", [0.0, 0.5, 0.9])
def test_ar1_variance_and_autocorrelation(phi):
    z = np.random.default_rng(0).standard_normal(200_000)
    e = ar1_from_innovations(z, phi)
    assert abs(e.mean()) < 0.03
    assert abs(e.var() - 1) < 0.03  # marginal variance stays 1 for every phi
    assert abs(np.corrcoef(e[1:], e[:-1])[0, 1] - phi) < 0.01
    assert abs(np.corrcoef(e[5:], e[:-5])[0, 1] - phi ** 5) < 0.015


def test_phi_zero_is_the_iid_sequence():
    z = np.random.default_rng(1).standard_normal(201)
    np.testing.assert_array_equal(ar1_from_innovations(z, 0.0), z)


def test_nonstationary_phi_rejected():
    with pytest.raises(ValueError):
        ar1_from_innovations(np.zeros(3), 1.0)


def test_draws_are_reproducible_and_independent_of_config():
    args = (300, 300, 200, 50, 30, 9141, 8892)
    a = draw_replication(np.random.SeedSequence(42, spawn_key=(3,)), *args)
    b = draw_replication(np.random.SeedSequence(42).spawn(4)[3], *args)
    np.testing.assert_array_equal(a.X_holdout, b.X_holdout)
    np.testing.assert_array_equal(a.subsets, b.subsets)
    assert a.start_ret + 201 <= 9141 and a.start_dev + 201 <= 8892
