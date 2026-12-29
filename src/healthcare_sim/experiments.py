"""Experiment orchestration and summary statistics."""
from __future__ import annotations
import pandas as pd
from .simulation import run_simulation
from .optimisation import allocate_capacity


def run_replications(config: dict, replications: int = 10, seed: int = 2026, days: int | None = None) -> pd.DataFrame:
    if replications < 1:
        raise ValueError("replications must be at least one")
    scenarios = [
        ("independent", False, False),
        ("collaboration", True, False),
        ("peak_collaboration", True, True),
    ]
    rows = []
    original_horizon = config["simulation"]["horizon_days"]
    if days is not None:
        config["simulation"]["horizon_days"] = int(days)
    try:
        for scenario, collaboration, peak in scenarios:
            for replication in range(replications):
                result = run_simulation(config, collaboration, peak, seed + replication)
                rows.append({"scenario": scenario, "replication": replication, **result})
    finally:
        config["simulation"]["horizon_days"] = original_horizon
    return pd.DataFrame(rows)


def run_allocation_benchmark(config: dict) -> pd.DataFrame:
    horizon = int(config["simulation"]["horizon_days"])
    demand = {k: int(round(v * horizon)) for k, v in config["demand"]["arrivals_per_day"].items()}
    mean_los = float(config["service_times_days"]["inpatient_mean"])
    # Convert bed stock into an approximate admission capacity over the horizon.
    capacities = {
        country: int((int(beds) * horizon) // mean_los)
        for country, beds in config["resources"]["inpatient_beds"].items()
    }
    travel = {
        ("A", "A"): 0.0, ("A", "B"): 2.0,
        ("B", "A"): 2.0, ("B", "B"): 0.0,
    }
    rows = []
    for label, allow in [("independent", False), ("collaboration", True)]:
        result = allocate_capacity(
            demand, capacities, travel, allow,
            config.get("optimisation", {}).get("unmet_demand_penalty", 1000.0),
        )
        rows.append({
            "scenario": label,
            "total_assigned": result["total_assigned"],
            "total_unmet": result["total_unmet"],
            "objective_value": result["objective_value"],
            **result["unmet"],
            **result["assignment"],
        })
    return pd.DataFrame(rows)
