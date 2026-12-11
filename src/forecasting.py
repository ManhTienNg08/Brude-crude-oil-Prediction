"""Point forecasts of the Brent price: the VPI re-evaluation.

This module re-implements the forecasting check described in the statement of purpose:
a base LSTM is compared with simple benchmarks on public Brent data. It is a
re-implementation from memory of a 2023 project, not the original model or data, so its
numbers are comparable to, not identical with, those of that project.

Two experiments:
    E1  price levels: one-step-ahead LSTM vs the naive forecast (yesterday's price) on a
        fixed test window, scored by MAPE, MAE and MASE, with a Diebold-Mariano test.
    E2  daily log-returns: one-step-ahead LSTM vs the zero-return forecast, with a rolling
        forecast origin (expanding training window, refit every `refit_every` days).
        The naive price forecast is the same as a zero log-return forecast.

Every forecast uses only data up to the previous trading day (no recursive forecasting).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats


# ---------------------------------------------------------------- accuracy measures

def mape(y, f) -> float:
    """Mean absolute percentage error, in percent."""
    y, f = np.asarray(y, float), np.asarray(f, float)
    return float(100 * np.mean(np.abs(y - f) / np.abs(y)))


def mae(y, f) -> float:
    y, f = np.asarray(y, float), np.asarray(f, float)
    return float(np.mean(np.abs(y - f)))


def mse(y, f) -> float:
    y, f = np.asarray(y, float), np.asarray(f, float)
    return float(np.mean((y - f) ** 2))


def mase(y, f, y_train) -> float:
    """Mean absolute scaled error (Hyndman & Koehler, 2006).

    The scale is the in-sample MAE of the one-step naive forecast on the training series,
    so MASE < 1 means the forecast beats the naive forecast's training-sample error.
    """
    scale = np.mean(np.abs(np.diff(np.asarray(y_train, float))))
    return mae(y, f) / float(scale)


def diebold_mariano(e1, e2, h: int = 1, loss: str = "squared") -> tuple[float, float]:
    """Diebold-Mariano test of equal predictive accuracy, with the Harvey et al. (1997)
    small-sample correction and a Student t reference with n - 1 degrees of freedom.

    e1, e2: forecast errors of model 1 and model 2 on the same targets.
    Returns (statistic, two-sided p-value). A negative statistic means model 1 has the
    smaller expected loss. The long-run variance uses autocovariances up to lag h - 1.
    """
    e1, e2 = np.asarray(e1, float), np.asarray(e2, float)
    if loss == "squared":
        d = e1 ** 2 - e2 ** 2
    elif loss == "absolute":
        d = np.abs(e1) - np.abs(e2)
    else:
        raise ValueError("loss must be 'squared' or 'absolute'")
    n = len(d)
    dbar = d.mean()
    dc = d - dbar
    lrv = np.dot(dc, dc) / n
    for k in range(1, h):
        lrv += 2 * np.dot(dc[k:], dc[:-k]) / n
    if lrv <= 0:
        return float("nan"), float("nan")
    stat = dbar / np.sqrt(lrv / n)
    stat *= np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    p = 2 * stats.t.sf(abs(stat), df=n - 1)
    return float(stat), float(p)


# ---------------------------------------------------------------- LSTM

@dataclass
class LSTMConfig:
    window: int = 30          # number of past values fed to the network
    hidden: int = 50
    layers: int = 1
    lr: float = 1e-3
    batch_size: int = 64
    max_epochs: int = 100
    patience: int = 10        # early stopping on the last `val_fraction` of the training series
    val_fraction: float = 0.1


@dataclass
class FittedLSTM:
    net: object
    mu: float
    sd: float
    window: int
    epochs: int


def make_windows(z: np.ndarray, window: int) -> tuple[np.ndarray, np.ndarray]:
    """Rows i = 0..T-window-1: inputs z[i:i+window], target z[i+window]."""
    z = np.asarray(z, float)
    T = len(z)
    if T <= window:
        raise ValueError("series shorter than the window")
    X = np.lib.stride_tricks.sliding_window_view(z[:-1], window)
    y = z[window:]
    return np.ascontiguousarray(X), y


def _net(cfg: LSTMConfig):
    import torch

    class Net(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.lstm = torch.nn.LSTM(1, cfg.hidden, num_layers=cfg.layers, batch_first=True)
            self.head = torch.nn.Linear(cfg.hidden, 1)

        def forward(self, x):
            out, _ = self.lstm(x.unsqueeze(-1))
            return self.head(out[:, -1, :]).squeeze(-1)

    return Net()


def fit_lstm(series: np.ndarray, cfg: LSTMConfig, seed: int) -> FittedLSTM:
    """Fit on a training series (standardised with its own mean and SD).

    The last `val_fraction` of the windows, in time order, is held out for early stopping;
    the weights of the epoch with the lowest validation loss are kept.
    """
    import torch

    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    series = np.asarray(series, float)
    mu, sd = float(series.mean()), float(series.std())
    X, y = make_windows((series - mu) / sd, cfg.window)
    n_val = max(1, int(round(len(y) * cfg.val_fraction)))
    Xt, yt = torch.tensor(X[:-n_val], dtype=torch.float32), torch.tensor(y[:-n_val], dtype=torch.float32)
    Xv, yv = torch.tensor(X[-n_val:], dtype=torch.float32), torch.tensor(y[-n_val:], dtype=torch.float32)

    net = _net(cfg)
    opt = torch.optim.Adam(net.parameters(), lr=cfg.lr)
    loss_fn = torch.nn.MSELoss()
    best, best_state, waited, epochs = np.inf, None, 0, 0
    for epoch in range(cfg.max_epochs):
        net.train()
        perm = torch.randperm(len(yt), generator=gen)
        for i in range(0, len(yt), cfg.batch_size):
            idx = perm[i:i + cfg.batch_size]
            opt.zero_grad()
            loss = loss_fn(net(Xt[idx]), yt[idx])
            loss.backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            v = float(loss_fn(net(Xv), yv))
        epochs = epoch + 1
        if v < best - 1e-7:
            best, waited = v, 0
            best_state = {k: t.detach().clone() for k, t in net.state_dict().items()}
        else:
            waited += 1
            if waited >= cfg.patience:
                break
    net.load_state_dict(best_state)
    net.eval()
    return FittedLSTM(net, mu, sd, cfg.window, epochs)


def predict_one_step(fitted: FittedLSTM, x: np.ndarray, positions) -> np.ndarray:
    """Forecast x[t] for each t in `positions` from the actual values x[t-window:t]."""
    import torch

    x = np.asarray(x, float)
    positions = np.asarray(positions, int)
    if positions.min() < fitted.window:
        raise ValueError("not enough history before the first forecast position")
    z = (x - fitted.mu) / fitted.sd
    inputs = np.stack([z[t - fitted.window:t] for t in positions])
    with torch.no_grad():
        out = fitted.net(torch.tensor(inputs, dtype=torch.float32)).numpy()
    return out.astype(float) * fitted.sd + fitted.mu


# ---------------------------------------------------------------- experiments

def _ts(value) -> pd.Timestamp:
    return pd.Timestamp(str(value))


def run_levels(df: pd.DataFrame, spec: dict, cfg: LSTMConfig, seeds, h: int = 1) -> tuple[pd.DataFrame, pd.DataFrame]:
    """E1. Returns (one row of scores per seed, test-window forecasts per seed)."""
    d = df[(df["Date"] >= _ts(spec["train_start"])) & (df["Date"] <= _ts(spec["test_end"]))].reset_index(drop=True)
    price = d["Price"].to_numpy(float)
    is_train = (d["Date"] <= _ts(spec["train_end"])).to_numpy()
    test_pos = np.flatnonzero((d["Date"] >= _ts(spec["test_start"])).to_numpy())
    y = price[test_pos]
    naive = price[test_pos - 1]
    y_train = price[is_train]

    rows, fc = [], []
    for seed in seeds:
        fitted = fit_lstm(y_train, cfg, seed)
        f = predict_one_step(fitted, price, test_pos)
        dm_sq = diebold_mariano(y - f, y - naive, h=h, loss="squared")
        dm_abs = diebold_mariano(y - f, y - naive, h=h, loss="absolute")
        rows.append({
            "seed": seed, "n_train": int(is_train.sum()), "n_test": len(y), "epochs": fitted.epochs,
            "mape_lstm": mape(y, f), "mape_naive": mape(y, naive),
            "mae_lstm": mae(y, f), "mae_naive": mae(y, naive),
            "mase_lstm": mase(y, f, y_train), "mase_naive": mase(y, naive, y_train),
            "dm_stat_abs": dm_abs[0], "dm_p_abs": dm_abs[1],
            "dm_stat_sq": dm_sq[0], "dm_p_sq": dm_sq[1],
        })
        fc.append(pd.DataFrame({"seed": seed, "Date": d["Date"].to_numpy()[test_pos],
                                "actual": y, "naive": naive, "lstm": f}))
    return pd.DataFrame(rows), pd.concat(fc, ignore_index=True)


def rolling_origins(eval_pos: np.ndarray, refit_every: int) -> list[np.ndarray]:
    """Split the evaluation positions into consecutive blocks; the model is refit at the
    start of each block and forecasts every day of the block one step ahead."""
    return [eval_pos[i:i + refit_every] for i in range(0, len(eval_pos), refit_every)]


def run_returns(df: pd.DataFrame, spec: dict, cfg: LSTMConfig, seeds, h: int = 1) -> tuple[pd.DataFrame, pd.DataFrame]:
    """E2. Returns (one row of scores per seed, daily forecasts per seed)."""
    from .real_data import log_returns_pct

    d = df[(df["Date"] >= _ts(spec["train_start"])) & (df["Date"] <= _ts(spec["eval_end"]))].reset_index(drop=True)
    r = log_returns_pct(d["Price"].to_numpy(float))   # r[i] is the return from day i to day i+1
    dates = d["Date"].to_numpy()[1:]
    eval_pos = np.flatnonzero(dates >= np.datetime64(_ts(spec["eval_start"])))
    blocks = rolling_origins(eval_pos, int(spec["refit_every"]))
    y = r[eval_pos]
    zero = np.zeros_like(y)

    rows, fc = [], []
    for seed in seeds:
        f = np.empty_like(y)
        k = 0
        epochs = []
        for b in blocks:
            fitted = fit_lstm(r[:b[0]], cfg, seed)          # expanding window: every return before the block
            f[k:k + len(b)] = predict_one_step(fitted, r, b)
            epochs.append(fitted.epochs)
            k += len(b)
        dm_sq = diebold_mariano(y - f, y - zero, h=h, loss="squared")
        dm_abs = diebold_mariano(y - f, y - zero, h=h, loss="absolute")
        rows.append({
            "seed": seed, "n_eval": len(y), "n_refits": len(blocks), "mean_epochs": float(np.mean(epochs)),
            "mse_lstm": mse(y, f), "mse_zero": mse(y, zero),
            "mae_lstm": mae(y, f), "mae_zero": mae(y, zero),
            "mse_improvement_pct": 100 * (1 - mse(y, f) / mse(y, zero)),
            "mae_improvement_pct": 100 * (1 - mae(y, f) / mae(y, zero)),
            "direction_hit_rate": float(np.mean(np.sign(f) == np.sign(y))),
            "dm_stat_sq": dm_sq[0], "dm_p_sq": dm_sq[1],
            "dm_stat_abs": dm_abs[0], "dm_p_abs": dm_abs[1],
        })
        fc.append(pd.DataFrame({"seed": seed, "Date": dates[eval_pos], "actual": y, "lstm": f}))
    return pd.DataFrame(rows), pd.concat(fc, ignore_index=True)


def seed_summary(scores: pd.DataFrame) -> pd.DataFrame:
    """Mean and SD across seeds of every numeric column except the seed itself."""
    num = scores.drop(columns=["seed"]).select_dtypes("number")
    return pd.DataFrame({"mean": num.mean(), "sd_across_seeds": num.std(ddof=1)}).reset_index(names="measure")
