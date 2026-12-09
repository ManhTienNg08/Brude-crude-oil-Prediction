"""Run one experiment configuration and save replication-level results.

Results go to results/raw/<config name>/ (git-ignored):
    semisynthetic_chunks/   one gzipped CSV per chunk of replications (resume skips finished chunks)
    semisynthetic.csv.gz    all replications, one row per replication x noise level x process x K
    real_windows.csv.gz     all rolling windows of the real-Brent designs
    run_info.json           configuration, git commit, package versions, run times

Usage:
    python scripts/run_experiment.py --config configs/smoke.yaml
    python scripts/run_experiment.py --config configs/main.yaml --n-jobs 4
"""
from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.experiment import run  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", required=True, help="YAML file in configs/")
    parser.add_argument("--n-jobs", type=int, default=1, help="parallel workers; results do not depend on it")
    args = parser.parse_args()
    out_dir = run(args.config, n_jobs=args.n_jobs)
    print(f"results written to {out_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
