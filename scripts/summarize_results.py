"""Turn the raw results of one run into tables (CSV + Markdown) and figures.

Usage:
    python scripts/summarize_results.py --run main

Reads results/raw/<run>/ and writes results/summaries/<run>/ and results/figures/<run>/.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import metrics, visualization  # noqa: E402
from src.conformal_methods import METHOD_LABELS, METHODS  # noqa: E402
from src.experiment import load_config  # noqa: E402
from src.real_data import load_brent, log_returns_pct, price_deviation  # noqa: E402

PROCESS_LABELS = {"iid": "IID Gaussian", "ar0.5": "AR(1), phi = 0.5", "ar0.9": "AR(1), phi = 0.9",
                  "brent_ret_iid": "Brent returns, shuffled", "brent_ret": "Brent returns, in time order",
                  "brent_dev": "Brent price deviation"}


def md_table(df: pd.DataFrame, digits: int = 2) -> str:
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if np.isnan(v) else f"{v:.{digits}f}"
        return str(v)
    head = "| " + " | ".join(map(str, df.columns)) + " |"
    sep = "|" + "|".join("---" for _ in df.columns) + "|"
    body = ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([head, sep, *body])


def cs(cov, se) -> str:
    return f"{cov:.2f} ({se:.2f})"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    raw = ROOT / "results" / "raw" / args.run
    out = ROOT / "results" / "summaries" / args.run
    figs = ROOT / "results" / "figures" / args.run
    out.mkdir(parents=True, exist_ok=True)
    info = json.loads((raw / "run_info.json").read_text(encoding="utf-8"))
    cfg = info["config"]
    md = [f"# Results summary: `{args.run}`", "",
          f"Configuration: `{info['config_file']}`; code commit `{info['git_commit']}`"
          f"{' (with uncommitted changes)' if info['git_dirty'] else ''}; Python {info['python']}, NumPy {info['numpy']}.",
          "Coverage in percent with Monte Carlo standard error in parentheses; differences in percentage points.", ""]

    semi = pd.read_csv(raw / "semisynthetic.csv.gz") if (raw / "semisynthetic.csv.gz").exists() else None
    real = pd.read_csv(raw / "real_windows.csv.gz") if (raw / "real_windows.csv.gz").exists() else None
    if semi is not None:  # tables follow the order of the configuration file
        rank = {**{v: i for i, v in enumerate(cfg["semisynthetic"]["noise_levels"])},
                **{v: i for i, v in enumerate(cfg["semisynthetic"]["processes"])}}
        semi = semi.sort_values(["noise_level", "process", "K", "rep"], key=lambda s: s.map(rank) if s.name in ("noise_level", "process") else s,
                                kind="stable").reset_index(drop=True)
    if real is not None:
        rank = {v: i for i, v in enumerate(cfg["real_data"]["designs"])}
        real = real.sort_values(["design", "K", "window"], key=lambda s: s.map(rank) if s.name == "design" else s, kind="stable").reset_index(drop=True)
    t1_semi = t1_real = shift = None

    if semi is not None:
        R = semi["rep"].nunique()
        t1_semi = metrics.coverage_table(semi, ["noise_level", "process", "K"])
        t1_semi.to_csv(out / "table1_semisynthetic.csv", index=False)
        wide = metrics.wide_by_rep(semi)
        shift = metrics.dependence_shift_table(wide, "iid")
        shift.to_csv(out / "table2a_dependence_shift_vs_iid.csv", index=False)
        shuf = metrics.dependence_shift_table(wide, "brent_ret_iid")
        shuf = shuf[shuf.process == "brent_ret"]
        shuf.to_csv(out / "table2b_brent_order_vs_shuffled.csv", index=False)
        comp = metrics.method_comparison_table(wide)
        comp.to_csv(out / "table2c_method_comparisons.csv", index=False)
        inter = metrics.interaction_table(wide)
        inter.to_csv(out / "table3_K_by_dependence_interaction.csv", index=False)

        md += [f"## Semi-synthetic design ({R:,} paired replications)", "", "### Table 1. Coverage and mean width", ""]
        t = t1_semi.copy()
        t["cell"] = [cs(c, s) for c, s in zip(t.coverage, t.se)]
        cov = t.pivot_table(index=["noise_level", "process", "K"], columns="method", values="cell", aggfunc="first", sort=False)[list(METHODS)]
        wid = t.pivot_table(index=["noise_level", "process", "K"], columns="method", values="width_mean", aggfunc="first", sort=False)[list(METHODS)]
        tab = cov.join(wid.add_prefix("width "), how="left").reset_index()
        tab["process"] = tab["process"].map(PROCESS_LABELS)
        md += [md_table(tab), ""]
        md += ["### Table 2a. Coverage shift relative to IID noise (paired)", ""]
        s2 = shift.copy()
        s2["cell"] = [cs(c, s) for c, s in zip(s2.coverage_shift_pp, s2.paired_se)]
        p2 = s2.pivot_table(index=["noise_level", "process", "K"], columns="method", values="cell", aggfunc="first", sort=False)[list(METHODS)].reset_index()
        p2["process"] = p2["process"].map(PROCESS_LABELS)
        md += [md_table(p2), ""]
        md += ["### Table 2b. Brent returns in time order minus the same returns shuffled (paired)", ""]
        s3 = shuf.copy()
        s3["cell"] = [cs(c, s) for c, s in zip(s3.coverage_shift_pp, s3.paired_se)]
        md += [md_table(s3.pivot_table(index=["noise_level", "K"], columns="method", values="cell", aggfunc="first", sort=False)[list(METHODS)].reset_index()), ""]
        md += ["### Table 2c. ModSel-CP minus each other method (paired coverage difference; mean width difference)", ""]
        c2 = comp.copy()
        c2["cell"] = [f"{c:+.2f} ({s:.2f}); width {w:+.2f}" for c, s, w in zip(c2.coverage_diff_pp, c2.paired_se, c2.width_diff_mean)]
        pc = c2.pivot_table(index=["noise_level", "process", "K"], columns="comparison", values="cell", aggfunc="first", sort=False).reset_index()
        pc["process"] = pc["process"].map(PROCESS_LABELS)
        md += [md_table(pc), ""]
        md += ["### Table 3. Effect of K and its interaction with dependence (paired)", ""]
        i3 = inter.copy()
        i3["delta_K"] = [cs(c, s) for c, s in zip(i3.delta_K_pp, i3.delta_K_se)]
        i3["interaction vs IID"] = ["" if np.isnan(c) else cs(c, s) for c, s in zip(i3.get("interaction_pp", np.nan), i3.get("interaction_se", np.nan))]
        i3["process"] = i3["process"].map(PROCESS_LABELS)
        md += [md_table(i3[["noise_level", "method", "process", "coverage_K5", "coverage_K50", "delta_K", "interaction vs IID"]]), ""]

    brent = load_brent()
    prices = brent["Price"].to_numpy()
    if real is not None:
        r = cfg["real_data"]
        t1_real = metrics.coverage_table(real, ["design", "K"], se="block", order_col="window")
        t1_real.to_csv(out / "table1_real_brent.csv", index=False)
        rc = metrics.real_method_comparisons(real)
        rc.to_csv(out / "table2_real_method_comparisons.csv", index=False)
        rk = metrics.real_K_effect(real)
        rk.to_csv(out / "table3_real_K_effect.csv", index=False)
        offset = r["n_lags"] + r["n_train"] + r["n_holdout"]
        ret_test_dates = brent["Date"].iloc[1:].reset_index(drop=True).iloc[offset:].reset_index(drop=True)
        era = metrics.coverage_by_era(real, ret_test_dates)
        era.to_csv(out / "table4_real_coverage_by_era.csv", index=False)
        md += ["## Rolling windows on the Brent series (block-bootstrap standard errors, 250-day blocks)", "",
               "### Table 1. Coverage and mean width", ""]
        t = t1_real.copy()
        t["cell"] = [cs(c, s) for c, s in zip(t.coverage, t.se)]
        cov = t.pivot_table(index=["design", "K"], columns="method", values="cell", aggfunc="first", sort=False)[list(METHODS)]
        wid = t.pivot_table(index=["design", "K"], columns="method", values="width_mean", aggfunc="first", sort=False)[list(METHODS)]
        md += [md_table(cov.join(wid.add_prefix("width ")).reset_index().assign(windows=t.groupby(["design", "K"], sort=False)["n"].first().to_numpy())), ""]
        rc2 = rc.copy()
        rc2["cell"] = [f"{c:+.2f} ({s:.2f}); width {w:+.2f}" for c, s, w in zip(rc2.coverage_diff_pp, rc2.block_bootstrap_se, rc2.width_diff_mean)]
        md += ["### Table 2. ModSel-CP minus each other method", "",
               md_table(rc2.pivot_table(index=["design", "K"], columns="comparison", values="cell", aggfunc="first", sort=False).reset_index()), ""]
        md += ["### Table 3. Effect of K (coverage at K = 50 minus K = 5)", "", md_table(rk), ""]
        md += ["### Table 4. Coverage by period of the test day (`ret` design, K = 50)", "", md_table(era, 1), ""]

    # Figures
    returns = log_returns_pct(prices)
    visualization.fig1_brent_dependence(brent["Date"], prices, {"log-return": returns, "|log-return|": np.abs(returns),
                                        "price deviation": price_deviation(prices, cfg["brent"]["deviation_window"])}, figs)
    if t1_semi is not None and t1_real is not None:
        sel = [("IID (orig. SNR)", "semi", ("snr_original", "iid")), ("V1", "semi", ("snr_original", "brent_ret")),
               ("IID (SNR = 1)", "semi", ("snr_1", "iid")), ("V2", "semi", ("snr_1", "brent_ret")),
               ("V3", "semi", ("snr_1", "brent_dev")), ("V4", "real", "ret"), ("V5", "real", "price")]
        pts = []
        for label, kind, key in sel:
            if kind == "semi":
                g = t1_semi[(t1_semi.noise_level == key[0]) & (t1_semi.process == key[1])]
            else:
                g = t1_real[t1_real.design == key]
            pts.append(g.assign(scenario=label)[["scenario", "K", "method", "coverage", "se", "width_mean"]])
        pts = pd.concat(pts, ignore_index=True)
        pts.to_csv(out / "scenario_overview.csv", index=False)
        visualization.fig2_coverage_by_scenario(pts, figs)
        rows = [("snr_1", "ar0.5", "AR(1), phi = 0.5"), ("snr_1", "ar0.9", "AR(1), phi = 0.9"),
                ("snr_1", "brent_ret_iid", "Brent returns, shuffled"), ("snr_1", "brent_ret", "Brent returns, in order (V2)"),
                ("snr_1", "brent_dev", "Brent price deviation (V3)")]
        visualization.fig3_dependence_shift(shift, rows, figs)
        k50 = pts[pts.K == 50]
        panel_map = {"IID (orig. SNR)": "IID, original SNR", "V2": "V2: Brent-return noise", "V4": "V4: real Brent returns"}
        p4 = []
        for sc, pan in panel_map.items():
            g = k50[k50.scenario == sc]
            wf = g.loc[g.method == "fixed", "width_mean"].iloc[0]
            p4.append(g.assign(panel=pan, rel_width=g["width_mean"] / wf))
        visualization.fig4_coverage_width(pd.concat(p4), figs)
        md += ["## Scenario overview (as in the report)", "",
               "V1: Brent-return noise, original SNR. V2: Brent-return noise, SNR = 1. V3: Brent price-deviation noise, SNR = 1. "
               "V4: forecasting real Brent log-returns. V5: forecasting the real Brent price level.", ""]
        ov = pts.copy()
        ov["cell"] = [cs(c, s) for c, s in zip(ov.coverage, ov.se)]
        md += [md_table(ov.pivot_table(index=["scenario", "K"], columns="method", values="cell", aggfunc="first", sort=False)[list(METHODS)].reset_index()), ""]
    md += ["## Figures", "", *[f"![{p.stem}](../../figures/{args.run}/{p.name})" for p in sorted(figs.glob("*.png"))], ""]
    md += ["Methods: " + "; ".join(f"`{m}` = {METHOD_LABELS[m]}" for m in METHODS) + "."]
    (out / "summary.md").write_text("\n".join(md), encoding="utf-8")
    print(f"tables in {out.relative_to(ROOT)}, figures in {figs.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
