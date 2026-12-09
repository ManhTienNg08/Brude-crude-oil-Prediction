import numpy as np

from src.candidate_models import draw_feature_subsets, fit_ridge_subsets, predict_subsets
from src.data_generation import sparse_theta


def test_ridge_matches_sklearn():
    from sklearn.linear_model import Ridge

    g = np.random.default_rng(5)
    X = g.standard_normal((300, 300))
    y = X @ sparse_theta(300) + g.standard_normal(300)
    subsets = draw_feature_subsets(g, 300, 30, 3)
    coef, icpt = fit_ridge_subsets(X, y, subsets, 0.1)
    for j in range(3):
        ref = Ridge(alpha=0.1).fit(X[:, subsets[j]], y)
        np.testing.assert_allclose(coef[j], ref.coef_, atol=1e-10)
        np.testing.assert_allclose(icpt[j], ref.intercept_, atol=1e-10)
        np.testing.assert_allclose(predict_subsets(X[:5], subsets, coef, icpt)[:, j], ref.predict(X[:5, subsets[j]]), atol=1e-10)


def test_candidate_sets_are_nested():
    a = draw_feature_subsets(np.random.default_rng(9), 300, 30, 50)
    b = draw_feature_subsets(np.random.default_rng(9), 300, 30, 5)
    np.testing.assert_array_equal(a[:5], b)


def test_models_are_diverse():
    g = np.random.default_rng(10)
    X = g.standard_normal((300, 300))
    y = X @ sparse_theta(300) + g.standard_normal(300)
    subsets = draw_feature_subsets(g, 300, 30, 50)
    F = predict_subsets(g.standard_normal((200, 300)), subsets, *fit_ridge_subsets(X, y, subsets, 0.1))
    corr = np.corrcoef(F.T)[np.triu_indices(50, 1)]
    assert corr.max() < 0.99  # no two candidate models are effectively identical
