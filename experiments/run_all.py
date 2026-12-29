"""Run the complete reproducible experiment suite."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from healthcare_sim.config import load_config
from healthcare_sim.experiments import run_replications, run_allocation_benchmark
from healthcare_sim.visualisation import plot_scenario_comparison, plot_waiting_times


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replications", type=int, default=None)
    parser.add_argument("--days", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    config = load_config(ROOT / "configs" / "simulation_config.yaml")
    reps = args.replications or config["simulation"]["replications"]
    seed = args.seed if args.seed is not None else config["simulation"]["seed"]

    results = run_replications(config, reps, seed, args.days)
    tables = ROOT / "results" / "tables"
    figures = ROOT / "results" / "figures"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)

    results.to_csv(tables / "replication_results.csv", index=False)
    metrics = [
        "completion_rate", "uncompleted", "cross_border_transfers", "transfer_rate",
        "mean_resource_wait_days", "inpatient_wait_days", "stepdown_wait_days",
        "inpatient_occupancy", "stepdown_occupancy",
    ]
    summary = results.groupby("scenario")[metrics].agg(["mean", "std"])
    summary.columns = [f"{metric}_{stat}" for metric, stat in summary.columns]
    summary.reset_index().to_csv(tables / "scenario_summary.csv", index=False)
    run_allocation_benchmark(config).to_csv(tables / "allocation_benchmark.csv", index=False)
    plot_scenario_comparison(summary.reset_index(), figures / "scenario_comparison.png")
    plot_waiting_times(results, figures / "waiting_time_distribution.png")
    print(summary.to_string())
    print(f"\nOutputs written to {tables} and {figures}")


if __name__ == "__main__":
    main()
