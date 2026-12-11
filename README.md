# Conformal prediction after model selection under temporal dependence: Brent crude oil

Does **ModSel-CP** (Liang, Zhu & Barber, 2026), a conformal method that stays valid after
choosing a model with the calibration data, keep its 90% coverage when the data are
temporally dependent like daily **Brent crude oil prices**?

This is an empirical study that reproduces and extends the regression simulation of the
paper. It proves no new theorem and does not claim validity under dependence.

## Main results

Empirical coverage in percent (Monte Carlo SE), nominal 90%, `K = 50` candidate models,
200 hold-out observations kept in time order, test point right after them.

| Scenario | Naive selection | YK-split | **ModSel-CP** | Fixed model |
|---|---|---|---|---|
| IID noise, paper's noise level | 87.27 (0.24) | 90.20 (0.21) | **89.81 (0.21)** | 90.11 (0.21) |
| V1 Brent-return noise, paper's noise level | 87.18 (0.24) | 89.86 (0.21) | **89.58 (0.22)** | 89.77 (0.21) |
| IID noise, noise variance = signal variance | 86.61 (0.24) | 90.05 (0.21) | **89.73 (0.21)** | 89.74 (0.21) |
| **V2 Brent-return noise, noise variance = signal variance (primary)** | 86.54 (0.24) | 89.69 (0.22) | **89.41 (0.22)** | 89.28 (0.22) |
| V3 Brent price-deviation noise | 86.62 (0.24) | 89.50 (0.22) | **89.33 (0.22)** | 89.19 (0.22) |
| **V4 Forecasting real Brent log-returns, rolling windows (secondary)** | 87.78 (0.79) | 89.63 (0.45) | **89.42 (0.71)** | 89.54 (0.76) |
| V5 Forecasting the real Brent price level | 87.75 (0.94) | 88.71 (0.56) | **87.75 (0.94)** | 83.09 (1.92) |

* **Selection effect reproduced.** Naive selection undercovers, more with 50 models than
  with 5; ModSel-CP fixes it (+2.86 points over naive in V2, paired SE 0.12) and is
  narrower than YK-split.
* **Dependence effect is small and not caused by selection.** Putting the Brent returns in
  their real time order instead of shuffled lowers ModSel-CP coverage by 0.60 points
  (paired SE 0.29) and the fixed model's by 0.69 (0.27), at `K = 50`.
* **No detected interaction between `K` and dependence** for ModSel-CP (within 1.1 SE in
  V1-V4).
* **The paper's design cannot see dependence**: with its noise level the noise is about
  1/16 of the residual variance, so the main analysis uses noise variance = signal variance.
* V5 is degenerate (one model always wins) and nonstationary; it is reported, not used.

Full tables: [`results/summaries/main/summary.md`](results/summaries/main/summary.md).
Report: [`docs/research_report.md`](docs/research_report.md) (English),
[`docs/bao_cao_conformal_brent_vi.pdf`](docs/bao_cao_conformal_brent_vi.pdf) (Vietnamese).

![Coverage by scenario](results/figures/main/fig2_coverage_by_scenario.png)

## VPI forecasting re-evaluation

A separate, smaller check behind the statement of purpose: does a base LSTM beat simple
benchmarks on Brent? It is a re-implementation from memory of a 2023 project, on the
public EIA data in `data/`, not the original model or data. Means over 5 seeds
(SD across seeds in parentheses):

| Experiment | LSTM | Benchmark | Diebold-Mariano p |
|---|---|---|---|
| E1 price level, test June-August 2023 (65 days): MAPE | 1.34% (0.02) | naive 1.35% | 0.34 (abs. error) |
| E1 MASE | 0.95 (0.02) | naive 0.96 | |
| E2 log-return, rolling origin 2019-2023 (1,184 days): MSE gain vs zero return | +0.19% (0.11) | zero return | 0.57 (sq. error) |
| E2 MAE gain vs zero return | -0.08% (0.06) | zero return | |

The LSTM cannot be told apart from the naive forecast. Its small MSE gain on returns comes
from March-May 2020; without those months it is 0.51% worse than the zero return. A check
with two more seeds gives LSTM MAPE 1.31% and 1.40% and MSE gains of 0.62% and 0.59%.
Details: [`docs/REPORT_vpi.md`](docs/REPORT_vpi.md) (Vietnamese) and the experiment log.

```bash
pip install -r requirements-vpi.txt
python scripts/run_vpi.py --config configs/vpi.yaml    # about 15 min on 2 CPU cores
```

## Quick start

Python 3.10 or later; runs on a laptop CPU (Apple Silicon included).

```bash
pip install -r requirements.txt
python scripts/fetch_official_modselcp.py          # optional: official code for the equivalence test
pytest                                             # 48 tests, a few seconds (LSTM tests skip without torch)
python scripts/run_experiment.py --config configs/smoke.yaml
python scripts/run_experiment.py --config configs/main.yaml --n-jobs 4   # about 3 min on 2 cores
python scripts/summarize_results.py --run main
pip install jupyter && jupyter notebook notebooks/  # optional: teaching notebooks
```

Results are identical for any `--n-jobs`; an interrupted run resumes from finished chunks.

## Repository layout

```
configs/      smoke, pilot, main, two pre-specified sensitivity runs (hold-out 100, 500), vpi
data/         Brent daily price snapshot (EIA, public domain) and its SHA-256
src/          conformal_methods, candidate_models, data_generation, real_data,
              experiment, metrics, visualization, forecasting (VPI re-evaluation)
scripts/      run_experiment, summarize_results, download_data, fetch_official_modselcp, run_vpi
tests/        unit tests, reproducibility tests, comparison with the official ModSel-CP code
notebooks/    01-04: teaching notebooks (explanations in Vietnamese)
results/      summaries/ and figures/ per run (raw results are regenerated, not committed)
docs/         methodology, experiment log, research report
```

## Status and honesty notes

* `configs/main.yaml` reproduces an exploratory run made before this repository existed;
  its results were seen before the configuration was written (see
  [`docs/experiment_log.md`](docs/experiment_log.md)).
* The two sensitivity configurations were committed before being run and have not been run.
* The official ModSel-CP repository has no license file, so its code is fetched into the
  git-ignored `vendor/` folder rather than copied here.

## Tóm tắt (tiếng Việt)

Dự án kiểm tra bằng thực nghiệm xem ModSel-CP có giữ coverage 90% khi dữ liệu phụ thuộc theo
thời gian như giá dầu Brent hay không. Kết quả: hiệu ứng chọn mô hình được tái lập và được
ModSel-CP sửa; thứ tự thời gian của Brent chỉ làm mất dưới 1 điểm % coverage, và mất như
nhau ở mô hình cố định không qua chọn lựa; không phát hiện tương tác giữa số mô hình và mức
phụ thuộc. Đây là mô phỏng, không phải chứng minh. Notebook `notebooks/01`–`04` giải thích từng
bước bằng tiếng Việt.

## References

* Liang, R., Zhu, W., Barber, R. F. (2026). Conformal prediction after data-dependent model
  selection. *JASA*. https://doi.org/10.1080/01621459.2026.2663588 · code:
  https://github.com/RuitingL/ModSel-CP
* Barber, R. F., Pananjady, A. (2026). Predictive inference for time series: why is split
  conformal effective despite temporal dependence? *ALT*, PMLR 313. arXiv:2510.02471.

Code: MIT License (see `LICENSE`). Author: Manh-Tien Nguyen.
