import copy
import pathlib

import numpy as np
import pandas as pd

from src.experiment import load_config, replication_records, brent_noise_sources, run_semisynthetic
from src.real_data import load_brent, log_returns_pct, price_deviation

ROOT = pathlib.Path(__file__).resolve().parents[1]
CFG = load_config(ROOT / "configs" / "smoke.yaml")


def test_brent_snapshot_is_the_committed_file():
    import hashlib

    digest = hashlib.sha256((ROOT / "data" / "brent-daily.csv").read_bytes()).hexdigest()
    assert digest == "a13b168a800c567c96ba0b671f22199b4d9a537631435271973608c135d86a2e"
    df = load_brent()
    assert len(df) == 9142 and len(log_returns_pct(df.Price.to_numpy())) == 9141
    assert len(price_deviation(df.Price.to_numpy())) == 8892


def test_replication_is_reproducible():
    r_std, d_std = brent_noise_sources(CFG)
    a = pd.DataFrame(replication_records(3, CFG, r_std, d_std))
    b = pd.DataFrame(replication_records(3, CFG, r_std, d_std))
    pd.testing.assert_frame_equal(a, b)
    assert len(a) == 2 * 6 * 2  # noise levels x processes x K


def test_reported_processes_do_not_change_the_data():
    r_std, d_std = brent_noise_sources(CFG)
    cfg = copy.deepcopy(CFG)
    cfg["semisynthetic"]["processes"] = ["brent_ret"]
    cfg["semisynthetic"]["noise_levels"] = {"snr_1": CFG["semisynthetic"]["noise_levels"]["snr_1"]}
    full = pd.DataFrame(replication_records(2, CFG, r_std, d_std))
    part = pd.DataFrame(replication_records(2, cfg, r_std, d_std))
    ref = full[(full.process == "brent_ret") & (full.noise_level == "snr_1")].reset_index(drop=True)
    pd.testing.assert_frame_equal(part, ref)


def test_parallel_equals_serial(tmp_path):
    a = run_semisynthetic(CFG, tmp_path / "serial", n_jobs=1)
    b = run_semisynthetic(CFG, tmp_path / "parallel", n_jobs=2)
    pd.testing.assert_frame_equal(a, b)
    assert a["rep"].nunique() == CFG["semisynthetic"]["replications"]


def test_resume_skips_finished_chunks(tmp_path):
    a = run_semisynthetic(CFG, tmp_path, n_jobs=1)
    first = sorted((tmp_path / "semisynthetic_chunks").glob("*.csv.gz"))[0]
    stamp = first.stat().st_mtime_ns
    b = run_semisynthetic(CFG, tmp_path, n_jobs=1)
    assert first.stat().st_mtime_ns == stamp
    pd.testing.assert_frame_equal(a, b)


def test_all_methods_share_data_within_a_replication():
    """Within one replication, the fixed model's result is identical for K = 5 and K = 50."""
    r_std, d_std = brent_noise_sources(CFG)
    df = pd.DataFrame(replication_records(1, CFG, r_std, d_std))
    for (_, _), g in df.groupby(["noise_level", "process"]):
        assert g["w_fixed"].nunique() == 1 and g["cov_fixed"].nunique() == 1
    assert np.isfinite(df[[c for c in df.columns if c.startswith("w_")]].to_numpy()).all()
