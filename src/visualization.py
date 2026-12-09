"""Figures 1-4 of the report. Each figure is saved as PNG and PDF."""
from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .conformal_methods import METHOD_LABELS, METHODS  # noqa: E402

COLORS = {"naive": "#c8552b", "split": "#5b9a94", "modsel": "#1f4e9c", "fixed": "#8c8c8c"}
MARKERS = {"naive": "s", "split": "^", "modsel": "o", "fixed": "D"}
WIDTH_IN = 6.7

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 8, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlelocation": "left", "savefig.dpi": 300, "savefig.bbox": "tight", "pdf.fonttype": 42,
})


def _save(fig, out_dir: pathlib.Path, name: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(out_dir / f"{name}.{ext}")
    plt.close(fig)


def _style(m: str) -> dict:
    return dict(fmt=MARKERS[m], color=COLORS[m], ms=4.4 if m == "modsel" else 3.6, lw=0.8, capsize=0,
                zorder=3 if m == "modsel" else 2, label=METHOD_LABELS[m])


def fig1_brent_dependence(dates: pd.Series, prices: np.ndarray, series: dict[str, np.ndarray], out_dir: pathlib.Path) -> None:
    """(a) Brent price; (b) autocorrelation of the three Brent-derived series up to lag 200."""
    from .real_data import autocorrelation

    fig, ax = plt.subplots(1, 2, figsize=(WIDTH_IN, 2.5), gridspec_kw={"wspace": 0.42, "width_ratios": [1, 1.05]})
    ax[0].plot(dates, prices, color="#444444", lw=0.6)
    ax[0].set(ylabel="USD per barrel", title="a   Daily Brent spot price")
    ax[0].xaxis.set_major_locator(mdates.YearLocator(10))
    ax[0].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax[0].margins(0.02)
    lags = np.arange(1, 201)
    colors = {"log-return": "#8c8c8c", "|log-return|": "#c8552b", "price deviation": "#1f4e9c"}
    spots = {"log-return": (105, -0.12), "|log-return|": (30, 0.2), "price deviation": (62, 0.66)}
    for label, x in series.items():
        ax[1].plot(lags, autocorrelation(x, lags), color=colors[label], lw=1.2)
        ax[1].text(*spots[label], label, color=colors[label], fontsize=8)
    ax[1].axhline(0, color="#bbbbbb", lw=0.6, zorder=0)
    ax[1].set(xlim=(0, 200), ylim=(-0.2, 1.05), xlabel="Lag (trading days)", ylabel="Autocorrelation",
              title="b   Autocorrelation of Brent series")
    _save(fig, out_dir, "fig1_brent_dependence")


def fig2_coverage_by_scenario(points: pd.DataFrame, out_dir: pathlib.Path) -> None:
    """points: columns scenario, K, method, coverage, se (scenarios in display order)."""
    scenarios = list(dict.fromkeys(points["scenario"]))
    fig, ax = plt.subplots(1, 2, figsize=(WIDTH_IN, 3.0), sharey=True, gridspec_kw={"wspace": 0.07})
    for a, K in zip(ax, (5, 50)):
        for j, m in enumerate(METHODS):
            sub = points[(points.K == K) & (points.method == m)].set_index("scenario").loc[scenarios]
            x = np.arange(len(scenarios)) + (j - 1.5) * 0.17
            a.errorbar(x, sub["coverage"], yerr=1.96 * sub["se"], **_style(m))
        a.axhline(90, color="#333333", lw=0.7, ls=(0, (4, 3)), zorder=1)
        a.set_xticks(range(len(scenarios)))
        a.set_xticklabels([s.replace(" ", "\n", 1) for s in scenarios])
        a.set(xlim=(-0.6, len(scenarios) - 0.4), title=f"K = {K} candidate models")
    ax[0].set_ylabel("Empirical coverage (%)")
    ax[1].text(len(scenarios) - 0.3, 90, "nominal\n90%", ha="left", va="center", fontsize=7, clip_on=False)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.16))
    _save(fig, out_dir, "fig2_coverage_by_scenario")


def fig3_dependence_shift(shift: pd.DataFrame, rows: list[tuple[str, str, str]], out_dir: pathlib.Path) -> None:
    """shift: dependence_shift_table output; rows: (noise_level, process, label), top to bottom."""
    fig, ax = plt.subplots(1, 2, figsize=(WIDTH_IN, 2.9), sharey=True, gridspec_kw={"wspace": 0.06, "left": 0.3})
    for a, K in zip(ax, (5, 50)):
        for j, m in enumerate(METHODS):
            ys, xs, es = [], [], []
            for i, (lv, p, _) in enumerate(rows):
                r = shift[(shift.noise_level == lv) & (shift.process == p) & (shift.K == K) & (shift.method == m)].iloc[0]
                ys.append(len(rows) - 1 - i + (1.5 - j) * 0.17)
                xs.append(r["coverage_shift_pp"])
                es.append(1.96 * r["paired_se"])
            st = _style(m)
            a.errorbar(xs, ys, xerr=es, **st)
        a.axvline(0, color="#333333", lw=0.7, zorder=1)
        for b in np.arange(0.5, len(rows) - 1):
            a.axhline(b, color="#e4e4e4", lw=0.6, zorder=0)
        a.set(xlim=(-1.7, 1.7), ylim=(-0.6, len(rows) - 0.4), title=f"K = {K}")
        a.tick_params(axis="y", length=0)
    ax[0].set_yticks(range(len(rows)))
    ax[0].set_yticklabels([lab for *_, lab in rows][::-1])
    fig.text(0.61, -0.02, "Coverage shift relative to IID noise (percentage points)", ha="center", va="top")
    fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.2))
    _save(fig, out_dir, "fig3_dependence_shift")


def fig4_coverage_width(points: pd.DataFrame, out_dir: pathlib.Path) -> None:
    """points: columns panel, method, coverage, se, rel_width (width / fixed-model width), K = 50."""
    panels = list(dict.fromkeys(points["panel"]))
    fig, ax = plt.subplots(1, len(panels), figsize=(WIDTH_IN, 2.6), sharey=True, sharex=True, gridspec_kw={"wspace": 0.07})
    for a, pan in zip(np.atleast_1d(ax), panels):
        for m in METHODS:
            r = points[(points.panel == pan) & (points.method == m)].iloc[0]
            a.errorbar([r["rel_width"]], [r["coverage"]], yerr=[1.96 * r["se"]], **_style(m))
        a.axhline(90, color="#333333", lw=0.7, ls=(0, (4, 3)), zorder=1)
        a.set(title=pan, xlim=(0.82, 1.03))
    ax[0].set_ylabel("Empirical coverage (%)")
    ax[len(panels) // 2].set_xlabel("Mean width relative to the fixed model")
    fig.legend(*ax[0].get_legend_handles_labels(), loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.17))
    _save(fig, out_dir, "fig4_coverage_width")
