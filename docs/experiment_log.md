# Experiment log

Dated record of decisions, deviations from the original plan, and runs. Newest entries last.

## 2026-12-09 — Exploratory run (outside this repository)

* Source audit of Liang, Zhu & Barber (2026), Barber & Pananjady (2026) and the official
  ModSel-CP code (`simulations_residual.py`, `mtds_func_residual.py`). The papers were read
  through automatic summaries of their full text; numbers and theorems should be checked
  against the original papers before they are quoted.
* Brent daily prices (1987-05-20 to 2026-12-01) profiled: log-returns have lag-1
  autocorrelation -0.004, absolute returns 0.257, and the price deviation from its trailing
  250-day mean 0.992. Dependence in returns is in volatility, not in the mean.
* Methods implemented and compared with the official functions on 3,000 random cases: no
  coverage disagreement for YK-baseline, YK-split or ModSel-CP. ModSel-CP lengths disagreed
  in 13 cases, all caused by the official `ModSel_res` sorting an `(m, 1)` array when
  `predict` returns arrays of shape `(1,)` for the test point; with scalar test predictions
  all lengths agree. Coverage is not affected.
* **Finding that changed the design:** with the paper's noise level (`sigma = 1`) the noise
  is about 1/16 of a candidate model's residual variance, so even AR(1) with `phi = 0.9`
  leaves the residuals almost uncorrelated (lag-1 autocorrelation 0.049). The original
  AR(1) plan would have reported "stable coverage" because it cannot see dependence.
  A second noise level, `snr_1` (`sigma = sqrt(15)`, noise variance = signal variance),
  was added.
* **Deviation:** 20,000 replications instead of the planned 5,000 (22 ms per replication;
  Monte Carlo SE halves). Replications 0-4,999 are the 5,000-replication run.
* **Deviation:** Brent-derived noise and rolling windows on the Brent series were added at
  the user's request ("start with Brent"); the AR(1) grid is kept as a reference.
* Five scenarios (V1-V5) were run and ranked by design quality; results in
  `docs/bao_cao_conformal_brent_vi.pdf` (Vietnamese report).

## 2026-12-10 — Repository created

* Code moved into `src/`, with tests. The repository code reproduces the exploratory run
  exactly: on the first 8 replications and the first 50 windows of each real-data design,
  every coverage indicator, selected model and number of retained models agrees, and
  widths agree to 1e-13.
* Analysis roles fixed: **primary V2**, **secondary V4**; V1, V3, V5 and the AR(1) grid as
  reproduction or appendix (`configs/main.yaml`).
* **Status of `configs/main.yaml`:** its results were seen on 2026-12-09, before the file was
  written. It is a reproduction, not a pre-registered test.
* **Pre-specified, not yet run:** `configs/sensitivity_n100.yaml` and
  `configs/sensitivity_n500.yaml` (hold-out size 100 and 500, V2 and V4 contrasts only),
  committed before any run.
* Main run from the committed code: see the next entry.

## 2026-12-10 — Main run

* `python scripts/run_experiment.py --config configs/main.yaml --n-jobs 2` from commit
  `2e55322` (`run_info.json` marks the tree as dirty only because docs and notebooks were
  not yet committed; `src/`, `scripts/` and `configs/` were unchanged). 20,000 replications
  in 168 s; rolling windows in 26 s (8,581 windows for `ret` and `ret_shuffled`, 8,582 for
  `price` and `price_shuffled_returns`).
* Agreement with the exploratory run: all 480,000 semi-synthetic records and all 68,652
  rolling-window records match; coverage indicators are identical and widths differ by at
  most 3e-14.
* Summaries and figures: `results/summaries/main/`, `results/figures/main/`.
* Note on the K-by-dependence interaction for ModSel-CP: across V1-V4 the largest
  |interaction| is 1.1 standard errors; across the whole grid it is 2.1 standard errors, at
  AR(1) `phi = 0.9` with the original noise level (+0.55, SE 0.26), where the design hardly
  sees the dependence. With 10 interaction contrasts per method in the semi-synthetic grid, one
  value near 2 SE is not unusual.

## 2026-12-11 — VPI forecasting re-evaluation (branch `vpi-forecasting`)

* Purpose: the statement of purpose reports a re-evaluation of a 2023 LSTM for Brent
  prices (naive MAPE 3.21%, LSTM gain of 1.26% on log-returns). No code for those numbers
  existed in this repository, so the check was re-implemented here: `src/forecasting.py`,
  `configs/vpi.yaml`, `scripts/run_vpi.py`, `tests/test_forecasting.py`.
* **Not the original model or data.** The LSTM is a base model rebuilt from memory (window
  30, one layer of 50 units, Adam, early stopping on the last 10% of the training series)
  on the public EIA snapshot in `data/`. Every setting in `configs/vpi.yaml` was fixed
  before the first run; none was tuned on the test window.
* E1 (price levels, train 2010-01-01 to 2023-05-31, test 2023-06-01 to 2023-08-31, 65 days,
  one-step forecasts from actual past prices, 5 seeds): naive MAPE 1.35%, LSTM 1.34% (seeds
  1.31-1.38%); MASE 0.96 and 0.95; Diebold-Mariano p between 0.14 and 0.50 by seed. In all
  five seeds early stopping did not trigger within 100 epochs.
* E2 (log-returns in percent, rolling origin from 2019-01-02 to 2023-08-31, 1,184 days,
  refit every 20 trading days on all returns since 2010, 60 refits, 5 seeds): the LSTM's
  MSE is 0.19% below the zero-return forecast's (SD across seeds 0.11), its MAE 0.08% above;
  direction hit rate 48.8%; Diebold-Mariano p 0.57 on average. Excluding March-May 2020 the
  LSTM's MSE is 0.51% above the zero forecast's: the small overall gain comes from the
  2020 crash months.
* **Discrepancy with the statement of purpose.** Neither 3.21% nor 1.26% is reproduced.
  On this test window the naive MAPE is 1.35%, and the LSTM's improvement over the zero
  return is 0.19% in MSE. The qualitative conclusion holds: the LSTM is not distinguishable
  from the naive forecast.
* First full run: 839 s on 2 CPU cores. Results: `results/summaries/vpi/`,
  `results/figures/vpi/`.
* Check run with seeds 6 and 7 (`results/summaries/vpi_check_seeds67/`, 349 s): E1 LSTM MAPE
  1.31% and 1.40% (seed 7 significantly worse than naive, DM p 0.02); E2 MSE gain 0.62% and
  0.59%, MAE gain 0.02% and -0.03%, DM p 0.28. Over all 7 seeds the LSTM MAPE ranges
  1.31-1.40% and the E2 MSE gain 0.06-0.62%: seed-to-seed variation is larger than the
  LSTM-benchmark difference. Conclusion unchanged.
