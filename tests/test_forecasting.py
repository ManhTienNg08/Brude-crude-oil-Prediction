"""Tests for src/forecasting.py (VPI re-evaluation)."""
import numpy as np
import pandas as pd
import pytest

from src.forecasting import (
    LSTMConfig,
    diebold_mariano,
    make_windows,
    mae,
    mape,
    mase,
    mse,
    rolling_origins,
)


def test_mape_by_hand():
    y = np.array([100.0, 50.0, 200.0])
    f = np.array([110.0, 45.0, 200.0])
    # |10|/100, |5|/50, 0 -> (0.1 + 0.1 + 0) / 3
    assert mape(y, f) == pytest.approx(100 * 0.2 / 3)


def test_naive_forecast_errors_by_hand():
    price = np.array([10.0, 11.0, 10.5, 12.0])
    y, naive = price[1:], price[:-1]
    assert mae(y, naive) == pytest.approx((1.0 + 0.5 + 1.5) / 3)
    assert mse(y, naive) == pytest.approx((1.0 + 0.25 + 2.25) / 3)


def test_mase_of_naive_on_its_own_training_series_is_one():
    rng = np.random.default_rng(0)
    x = 50 + np.cumsum(rng.normal(size=500))
    assert mase(x[1:], x[:-1], x) == pytest.approx(1.0)


def test_diebold_mariano_sign_flips_when_models_swap():
    rng = np.random.default_rng(1)
    e1, e2 = rng.normal(size=300), 1.3 * rng.normal(size=300)
    s12, p12 = diebold_mariano(e1, e2)
    s21, p21 = diebold_mariano(e2, e1)
    assert s12 == pytest.approx(-s21)
    assert p12 == pytest.approx(p21)
    assert s12 < 0  # model 1 has the smaller errors


def test_diebold_mariano_identical_errors_is_undefined():
    e = np.random.default_rng(2).normal(size=50)
    stat, p = diebold_mariano(e, e)
    assert np.isnan(stat) and np.isnan(p)


def test_make_windows_uses_only_the_past():
    z = np.arange(10.0)
    X, y = make_windows(z, 3)
    assert X.shape == (7, 3)
    assert np.array_equal(X[0], [0, 1, 2]) and y[0] == 3
    assert np.array_equal(X[-1], [6, 7, 8]) and y[-1] == 9


def test_rolling_origins_cover_every_evaluation_day_once():
    pos = np.arange(100, 153)
    blocks = rolling_origins(pos, 20)
    assert [len(b) for b in blocks] == [20, 20, 13]
    assert np.array_equal(np.concatenate(blocks), pos)


def test_lstm_same_seed_same_forecasts():
    pytest.importorskip("torch")
    from src.forecasting import fit_lstm, predict_one_step

    rng = np.random.default_rng(3)
    x = np.sin(np.arange(300) / 8) + 0.1 * rng.normal(size=300)
    cfg = LSTMConfig(window=10, hidden=8, max_epochs=3, patience=2)
    f1 = predict_one_step(fit_lstm(x[:250], cfg, seed=7), x, np.arange(250, 300))
    f2 = predict_one_step(fit_lstm(x[:250], cfg, seed=7), x, np.arange(250, 300))
    assert np.allclose(f1, f2)


def test_forecast_uses_values_before_the_target_only():
    pytest.importorskip("torch")
    from src.forecasting import fit_lstm, predict_one_step

    x = np.linspace(0, 1, 120)
    cfg = LSTMConfig(window=5, hidden=4, max_epochs=2, patience=1)
    fitted = fit_lstm(x[:100], cfg, seed=0)
    changed = x.copy()
    changed[110:] += 100.0          # change the target and everything after it
    a = predict_one_step(fitted, x, [110])
    b = predict_one_step(fitted, changed, [110])
    assert np.allclose(a, b)


def test_run_levels_on_a_small_series():
    pytest.importorskip("torch")
    from src.forecasting import run_levels

    dates = pd.bdate_range("2020-01-01", periods=260)
    price = 60 + np.cumsum(np.random.default_rng(4).normal(size=260))
    df = pd.DataFrame({"Date": dates, "Price": price})
    spec = {"train_start": "2020-01-01", "train_end": str(dates[199].date()),
            "test_start": str(dates[200].date()), "test_end": str(dates[-1].date())}
    scores, fc = run_levels(df, spec, LSTMConfig(window=10, hidden=4, max_epochs=2, patience=1), [0])
    assert scores.loc[0, "n_test"] == 60 and len(fc) == 60
    assert np.allclose(fc["naive"].to_numpy(), price[199:259])
