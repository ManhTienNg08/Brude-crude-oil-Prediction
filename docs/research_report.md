# Conformal prediction after model selection under temporal dependence: a Brent crude oil study

*Independent research project, December 2026. Numbers come from `results/summaries/main/`
(configuration `configs/main.yaml`). A longer Vietnamese version of this report, with the
exploratory run's ranking of five designs, is `docs/bao_cao_conformal_brent_vi.pdf`.*

## 1. Motivation

At the Vietnam Petroleum Institute I chose LSTM configurations for daily Brent, LPG and
natural-gas price forecasts by their point-forecast accuracy. That work did not use
conformal prediction. It raised a question this project studies in a simpler, controlled
setting: when the data used to choose a model are also used to calibrate its prediction
interval, is the interval still valid, and does temporal dependence make this worse?
The selection rule here is the one studied by Liang, Zhu & Barber (2026), choosing the
model with the narrowest interval, which is related to but not the same as choosing by
forecast accuracy.

## 2. What is established and what is not

| Statement | Status |
|---|---|
| Selecting the narrowest interval and calibrating on the same data undercovers; ModSel-CP restores finite-sample marginal coverage | Established for exchangeable data (Liang, Zhu & Barber 2026, Theorem 3.1) |
| Split conformal with a pretrained score loses little coverage under stationary beta-mixing dependence | Established with explicit bounds (Barber & Pananjady 2026) |
| Whether ModSel-CP can be adapted to non-exchangeable data | Stated as open (Liang, Zhu & Barber 2026, Section 6.2) |
| How ModSel-CP behaves under Brent-like dependence | This project, empirical only |

## 3. Questions

* RQ1-RQ2. Under IID data, does naive selection undercover more as the number of candidate
  models `K` grows, and does ModSel-CP behave as reported?
* RQ3. Does temporal dependence reduce the coverage of ModSel-CP?
* RQ4. Does the effect of `K` change with the strength of dependence?
* RQ5. How do the methods trade coverage against width?

## 4. Design

See `docs/methodology.md`. In brief: the regression setting of Liang, Zhu & Barber (2026,
Section 5.1) with `d = 300`, 50 pretrained ridge models on random 10% feature subsets,
`n = 200` hold-out points kept in time order, the test point right after them, `K = 5`
nested in `K = 50`, nominal coverage 90%. Four methods share every data set: naive
selection (YK-baseline), YK-split, ModSel-CP, and split conformal with a model fixed in
advance. The hold-out/test noise is IID, AR(1), or taken from Brent (daily log-returns in
time order, the same returns shuffled, or the price's deviation from its 250-day mean),
each scaled to variance 1. 20,000 paired replications. A second design forecasts the Brent
series itself with rolling windows (300 training days, 200 hold-out days, next day as test).

## 5. Results

### 5.1 Replication under IID data (RQ1, RQ2)

At the paper's noise level, naive selection covers 88.89% with `K = 5` and 87.27% with
`K = 50` (SE 0.22-0.24). ModSel-CP covers 90.21% and 89.81%, YK-split 89.91% and 90.20%.
At `K = 50` ModSel-CP is narrower than YK-split (mean width 12.23 vs 12.48) and than the
fixed model (13.31). This is the pattern the paper reports.

### 5.2 The paper's design barely sees dependence

With noise variance 1, a candidate model's residual is about 15 parts error from seeing
30 of 300 features (independent over time) to 1 part noise. Even AR(1) noise with
`phi = 0.9` gives residuals with lag-1 autocorrelation 0.05, and coverage does not move
with `phi`. A design in which dependence cannot reach the scores cannot test RQ3. The main
analysis therefore uses noise variance equal to signal variance (`snr_1`), where the same
AR(1) noise gives residual autocorrelation 0.39.

### 5.3 Brent-type dependence (RQ3)

Primary scenario V2 (`snr_1`, Brent returns as noise), `K = 50`:

| | Naive | YK-split | ModSel-CP | Fixed model |
|---|---|---|---|---|
| Coverage, returns in time order | 86.54 (0.24) | 89.69 (0.22) | 89.41 (0.22) | 89.28 (0.22) |
| Shift vs the same returns shuffled, pp (paired SE) | −0.69 (0.32) | −0.19 (0.29) | −0.60 (0.29) | −0.69 (0.27) |

The time order of Brent returns lowers coverage by about 0.6-0.7 points, roughly two
standard errors, and it does so equally for the fixed model, which involves no selection.
On real Brent data (V4, forecasting log-returns, `K = 50`), ModSel-CP covers 89.42%
(block-bootstrap SE 0.71) against 90.00% (0.23) when the same returns are shuffled.
The strongest dependence (V3, price deviation as noise) lowers the coverage of the three
methods with a guarantee by 0.4-0.8 points, similarly for each of them.

### 5.4 Selection effect and dependence (RQ4)

ModSel-CP's coverage advantage over naive selection is stable: +2.54 points (paired SE 0.11)
under IID noise, +2.86 (0.12) in V2, +2.71 (0.11) in V3 and +1.64 (0.16) in V4, all at
`K = 50`. For ModSel-CP, the change in the `K` effect between dependent and IID noise is
within 1.1 standard errors in V1-V4. No interaction between `K` and dependence is detected
in this design. These are descriptive contrasts, not bounds.

### 5.5 Coverage and width (RQ5)

Naive selection is narrowest and below 90% everywhere. ModSel-CP is about 8% narrower than
the fixed model under IID data and 4% narrower in V2, while keeping coverage; on real Brent
returns (V4) the gain is under 1%, because candidate models built from lagged returns predict
almost the same thing. Forecasting the price level (V5) makes selection degenerate: the
model that contains lag 1 is selected in every window, so ModSel-CP equals naive selection.

## 6. Interpretation

Across these designs, the coverage cost of Brent-like temporal dependence is below one
percentage point and appears to be a property of split conformal calibration under
dependence rather than of model selection: the fixed-model reference loses as much. This is
consistent with Barber & Pananjady's explanation for pretrained scores, but it is not
covered by their theory, because in ModSel-CP the selected model depends on the very
observations used for calibration.

## 7. Limitations

* A simulation that shows little undercoverage does not establish validity under
  dependence.
* Brent windows in the semi-synthetic design come from one historical series, so their
  standard errors are conditional on it; the real-data design has one series and
  overlapping windows.
* Effects of 0.3-0.7 points sit near two standard errors among many comparisons.
* One hold-out size, one `alpha`, one score and one model family. Hold-out sizes 100 and
  500 are pre-specified (`configs/sensitivity_*.yaml`) but not yet run.
* Coverage is marginal; on real data it ranges from 88.3% to 90.7% across periods.
* The noise level `snr_1` and the Brent-derived noise are choices of this project.

## 8. Question for future work

Barber & Pananjady bound the coverage loss of split conformal by a term of order `tau/n` plus
a beta-mixing coefficient at lag `tau`. Here the loss from dependence did not grow when `K`
went from 5 to 50. Is there a bound of the same form for ModSel-CP in which `K` does not
multiply the dependence term, and what condition on the candidate class would give it?

## 9. Reproducing

```
pip install -r requirements.txt
python scripts/fetch_official_modselcp.py      # optional: for the equivalence test
pytest
python scripts/run_experiment.py --config configs/main.yaml --n-jobs 4
python scripts/summarize_results.py --run main
```

## References

* Liang, R., Zhu, W., Barber, R. F. (2026). Conformal prediction after data-dependent model
  selection. *Journal of the American Statistical Association*.
  https://doi.org/10.1080/01621459.2026.2663588
* Barber, R. F., Pananjady, A. (2026). Predictive inference for time series: why is split
  conformal effective despite temporal dependence? *Algorithmic Learning Theory*, PMLR 313.
  arXiv:2510.02471.
* Official ModSel-CP code: https://github.com/RuitingL/ModSel-CP
* Brent data: U.S. EIA, via https://github.com/datasets/oil-prices
