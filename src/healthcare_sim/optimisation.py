"""Static integer capacity allocation using SciPy's MILP solver."""
from __future__ import annotations
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def allocate_capacity(
    demand: dict[str, int],
    capacities: dict[str, int],
    travel_cost: dict[tuple[str, str], float],
    allow_cross_border: bool,
    unmet_penalty: float = 1000.0,
) -> dict:
    """Allocate integer patient counts from origins to facilities.

    Demand balance is exact: each origin's demand is either assigned to a
    facility or recorded as unmet. Facility capacity is never exceeded.
    """
    origins = list(demand)
    facilities = list(capacities)
    if not origins or not facilities:
        raise ValueError("Demand and capacity dictionaries must be non-empty")
    if any(int(v) < 0 for v in demand.values()) or any(int(v) < 0 for v in capacities.values()):
        raise ValueError("Demand and capacities must be non-negative")
    if unmet_penalty <= 0:
        raise ValueError("unmet_penalty must be positive")

    pairs = [(o, f) for o in origins for f in facilities]
    n_x, n_u = len(pairs), len(origins)
    n = n_x + n_u
    objective = np.zeros(n)
    lower = np.zeros(n)
    upper = np.full(n, np.inf)
    integrality = np.ones(n, dtype=int)

    for k, (origin, facility) in enumerate(pairs):
        objective[k] = float(travel_cost.get((origin, facility), 0.0))
        if not allow_cross_border and origin != facility:
            upper[k] = 0.0
    for i in range(n_u):
        objective[n_x + i] = unmet_penalty

    rows, lb, ub = [], [], []
    # Each origin's demand must be assigned or explicitly unmet.
    for i, origin in enumerate(origins):
        row = np.zeros(n)
        for k, pair in enumerate(pairs):
            if pair[0] == origin:
                row[k] = 1.0
        row[n_x + i] = 1.0
        rows.append(row)
        lb.append(float(demand[origin]))
        ub.append(float(demand[origin]))

    # Facility capacity constraints.
    for facility in facilities:
        row = np.zeros(n)
        for k, pair in enumerate(pairs):
            if pair[1] == facility:
                row[k] = 1.0
        rows.append(row)
        lb.append(-np.inf)
        ub.append(float(capacities[facility]))

    result = milp(
        c=objective,
        integrality=integrality,
        bounds=Bounds(lower, upper),
        constraints=LinearConstraint(np.vstack(rows), np.array(lb), np.array(ub)),
        options={"disp": False},
    )
    if not result.success or result.x is None:
        raise RuntimeError(f"Capacity allocation failed: {result.message}")

    assignment = {
        f"{origin}_to_{facility}": int(round(result.x[k]))
        for k, (origin, facility) in enumerate(pairs)
    }
    unmet = {
        origin: int(round(result.x[n_x + i]))
        for i, origin in enumerate(origins)
    }
    return {
        "assignment": assignment,
        "unmet": unmet,
        "objective_value": float(result.fun),
        "total_assigned": int(sum(assignment.values())),
        "total_unmet": int(sum(unmet.values())),
    }
