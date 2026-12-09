# Methodology

This file states what the code does and why. Facts taken from the papers or the official
code are marked **[source]**; choices made for this project are marked **[project choice]**.

## 1. Question

When a prediction model is chosen with the same hold-out data that calibrate its
conformal prediction interval, the interval can undercover. ModSel-CP (Liang, Zhu &
Barber, 2026) corrects for this and guarantees marginal coverage when the data are
exchangeable **[source]**. Split conformal prediction with a fixed score function is known
to stay close to its nominal coverage under some forms of temporal dependence
(Barber & Pananjady, 2026) **[source]**. This project asks, empirically, whether the second
observation carries over to the first method: does ModSel-CP keep its coverage when the
hold-out and test observations are temporally dependent, as daily Brent oil prices are?

This is a simulation study. It proves nothing; a lack of undercoverage in these designs is
not a guarantee for dependent data.

## 2. Scores, quantile and methods

All methods use absolute residual scores `S_j(x, y) = |y - f_j(x)|` of `K` candidate models
fitted on separate training data. With `n` hold-out points and miscoverage `alpha`, the
split-conformal radius of model `j` is the `k`-th smallest hold-out score,
`k = ceil((n + 1)(1 - alpha))` **[source, Section 2.1]**. For `n = 200`, `alpha = 0.1`:
`k = 181`. If `k > n` the set is the whole line. `k` is computed in exact rational
arithmetic (`src/conformal_methods.py::conformal_rank`). NumPy's interpolated quantile is
never used.

| Method | Selection | Calibration | Guarantee under exchangeability |
|---|---|---|---|
| A. Naive (YK-baseline) **[source, 2.3]** | model with the smallest radius on all `n` points | the same `n` points | none; undercovers, more so as `K` grows |
| B. YK-split **[source, 2.3]** | first `ceil(n/2)` points | remaining points | yes |
| C. ModSel-CP **[source, 3.1.1]** | selection repeated with the hypothetical test point included | the same `n` points | yes (Theorem 3.1) |
| D. Fixed model **[project choice]** | none: model 1, designated before any data are seen | all `n` points | yes (ordinary split conformal) |

ModSel-CP for residual scores: let `u = min_j S_{j,(k)}` and
`M = {j : S_{j,(k-1)} <= u}`. The prediction set is the union over `j` in `M` of
`[f_j(x) - u, f_j(x) + u]` **[source, Theorem 3.2 and the official `ModSel_res`]**. Its width
is reported as the exact total length of the union; the length of the enclosing interval
and the number of disjoint pieces are stored as well.

Conventions shared with the official code: ties in selection go to the smallest index;
a test value on an interval boundary counts as covered.

## 3. Semi-synthetic design (scenarios V1-V3 and the AR(1) grid)

Taken from Section 5.1 of the paper and `simulations_residual.py` **[source]**:

* `d = 300`, `X ~ N(0, I_d)` independent over time, `theta_j = 1` for `j` a multiple of 20
  (15 non-zero entries, `||theta||^2 = 15`);
* 300 independent training observations with `N(0, 1)` noise;
* each candidate model is ridge regression (`sklearn` `alpha = 0.1`, intercept not
  penalised) on 30 random features (10%).

Changes **[project choice]**:

* The training set and the models are drawn again in every replication (the official code
  trains them once per configuration), so coverage averages over training sets too.
* The hold-out and test noise `sigma * e_t` is a sequence of length 201 in time order; the
  test point is observation 201, right after the hold-out block, with no gap and no
  shuffling. Every `e_t` sequence has marginal variance 1:

| Process | Construction |
|---|---|
| `iid` | `N(0, 1)` |
| `ar0.5`, `ar0.9` | `e_t = phi e_{t-1} + sqrt(1 - phi^2) z_t`, `e_0 = z_0 ~ N(0, 1)`; same `z` as `iid` |
| `brent_ret` | 201 consecutive standardized daily Brent log-returns, random start |
| `brent_ret_iid` | 201 standardized Brent log-returns drawn independently: same marginal, no time order |
| `brent_dev` | 201 consecutive standardized values of log price minus its trailing 250-day mean |

  The innovation variance `1 - phi^2` keeps the marginal variance at 1, so changing `phi`
  changes only the dependence, never the noise size.
* Two noise levels: `snr_original` (`sigma = 1`, as in the paper) and `snr_1`
  (`sigma = sqrt(15)`: noise variance equals signal variance). With `sigma = 1`, the
  noise is about 1/16 of the residual variance of a candidate model (the rest is error
  from seeing only 30 of 300 features, which is independent over time), so dependent noise
  barely reaches the scores. `snr_1` was added for that reason after the exploratory run
  (see `experiment_log.md`).
* `K = 5` is the first 5 of the 50 models, so the model classes are nested.

Pairing: in one replication the training set, models, covariates and test point are shared
by every method, process, noise level and `K`; only the noise sequence differs between
processes. Replication `r` uses `SeedSequence(master_seed, spawn_key=(r,))`.

## 4. Rolling-window design on the Brent series (scenarios V4, V5)

**[project choice]** The target is the Brent series itself: daily log-return in percent
(V4) or price level (V5). Features are its 60 previous values; each candidate model is ridge
(`lambda = 0.1`) on 6 of those lags, from a list of 50 lag subsets fixed in advance. Each
window trains on 300 days, uses the next 200 days as hold-out and the following day as the
test point; the window moves one day at a time. Controls: the same design on the returns in
shuffled order (and on the price path rebuilt from them). Because windows overlap,
standard errors come from a circular block bootstrap with 250-day blocks and 2,000
resamples.

Unlike the semi-synthetic design, the models here are trained on the segment right before
the hold-out block, so they are not independent of it. That is the "trained on an earlier
segment" case of Barber & Pananjady, not their pretrained case.

## 5. Scenarios

| Scenario | Design | Noise level / target | Role |
|---|---|---|---|
| V1 | semi-synthetic, `brent_ret` | `snr_original` | appendix: the paper's design is insensitive |
| V2 | semi-synthetic, `brent_ret` vs `brent_ret_iid` and `iid` | `snr_1` | **primary** |
| V3 | semi-synthetic, `brent_dev` | `snr_1` | appendix: strongest dependence |
| V4 | rolling windows, log-returns vs shuffled | real data | **secondary** |
| V5 | rolling windows, price level | real data | appendix: selection degenerates, series nonstationary |

## 6. Metrics

* Coverage: share of replications (windows) whose set contains the test response. This is
  marginal coverage, averaged over data sets and test points, not conditional coverage.
* Monte Carlo SE: `sqrt(p(1 - p)/R)`; about 0.21 points at `p = 0.9`, `R = 20,000`.
* Paired difference between methods or processes: `D_r = C_{r,A} - C_{r,B}`, SE
  `sd(D_r)/sqrt(R)`. Pairing removes the variation the two share, so it is far more
  precise than comparing two separate SEs.
* Effect of `K`: `Delta_K = cov(K = 50) - cov(K = 5)`; interaction with dependence:
  `Delta_K(process) - Delta_K(iid)`, both per replication. These are descriptive
  quantities, not bounds.
* Width: mean, median, SD, 5% and 95% quantiles, and the share of infinite sets.

## 7. Validation

`tests/` checks the quantile rank against exact arithmetic, the finite-sample rank
argument under exchangeability, AR(1) mean, variance and autocorrelation, that `phi = 0`
gives the IID sequence, nested candidate sets, ridge against `sklearn`, that a replication's
data do not depend on what a run reports, identical results for serial and parallel runs,
resume, and agreement with the official `YKbaseline_res`, `YKsplit_res` and `ModSel_res`
on 600 random cases (after `scripts/fetch_official_modselcp.py`).

## References

* Liang, R., Zhu, W., Barber, R. F. (2026). Conformal prediction after data-dependent model
  selection. *Journal of the American Statistical Association*.
  https://doi.org/10.1080/01621459.2026.2663588 (arXiv:2408.07066v4). Code:
  https://github.com/RuitingL/ModSel-CP
* Barber, R. F., Pananjady, A. (2026). Predictive inference for time series: why is split
  conformal effective despite temporal dependence? *Algorithmic Learning Theory*, PMLR 313.
  arXiv:2510.02471v2.
