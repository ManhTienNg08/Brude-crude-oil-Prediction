import numpy as np
import pandas as pd

from src import metrics


def test_paired_se_smaller_than_unpaired_for_correlated_outcomes():
    rng = np.random.default_rng(0)
    common = rng.random(5000) < 0.9
    flip = rng.random(5000) < 0.02
    a, b = common.astype(float), (common ^ flip).astype(float)
    _, paired = metrics._diff(a, b)
    unpaired = 100 * np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    assert paired < unpaired / 2


def test_block_bootstrap_se_reflects_dependence():
    rng = np.random.default_rng(1)
    iid = rng.standard_normal(4000)
    smooth = np.convolve(rng.standard_normal(4250), np.ones(250) / np.sqrt(250), mode="valid")[:4000]
    naive_se = iid.std(ddof=1) / np.sqrt(4000)
    assert 0.7 < metrics.block_bootstrap_se(iid, block=50) / naive_se < 1.3
    assert metrics.block_bootstrap_se(smooth, block=250) > 3 * smooth.std(ddof=1) / np.sqrt(4000)


def test_coverage_table_counts_infinite_widths():
    df = pd.DataFrame({"g": ["a"] * 4, **{f"cov_{m}": [1, 1, 0, 1] for m in ("naive", "split", "modsel", "fixed")},
                       **{f"w_{m}": [1.0, 2.0, np.inf, 3.0] for m in ("naive", "split", "modsel", "fixed")}})
    t = metrics.coverage_table(df, ["g"])
    row = t[t.method == "naive"].iloc[0]
    assert row.coverage == 75.0 and row.infinite_width_pct == 25.0 and row.width_mean == 2.0
