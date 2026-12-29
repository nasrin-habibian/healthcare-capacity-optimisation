from healthcare_sim.optimisation import allocate_capacity


def test_allocation_respects_capacity_and_demand():
    result = allocate_capacity(
        {"A": 8, "B": 8}, {"A": 10, "B": 10},
        {("A", "A"): 0, ("A", "B"): 2, ("B", "A"): 2, ("B", "B"): 0},
        allow_cross_border=True,
    )
    assert result["total_assigned"] + result["total_unmet"] == 16
    assert result["total_unmet"] == 0
    assert sum(v for k, v in result["assignment"].items() if k.endswith("_to_A")) <= 10
    assert sum(v for k, v in result["assignment"].items() if k.endswith("_to_B")) <= 10


def test_independent_mode_forbids_cross_border_assignments():
    result = allocate_capacity(
        {"A": 8, "B": 8}, {"A": 5, "B": 10},
        {("A", "A"): 0, ("A", "B"): 2, ("B", "A"): 2, ("B", "B"): 0},
        allow_cross_border=False,
    )
    assert result["assignment"]["A_to_B"] == 0
    assert result["assignment"]["B_to_A"] == 0
    assert result["unmet"]["A"] == 3


def test_zero_demand_is_valid():
    result = allocate_capacity({"A": 0, "B": 0}, {"A": 2, "B": 2}, {}, True)
    assert result["total_assigned"] == 0
    assert result["total_unmet"] == 0


def test_collaboration_uses_partner_capacity_to_reduce_unmet_demand():
    demand = {"A": 8, "B": 4}
    capacities = {"A": 4, "B": 8}
    travel = {("A", "A"): 0, ("A", "B"): 2, ("B", "A"): 2, ("B", "B"): 0}
    independent = allocate_capacity(demand, capacities, travel, allow_cross_border=False)
    collaborative = allocate_capacity(demand, capacities, travel, allow_cross_border=True)
    assert independent["total_unmet"] == 4
    assert collaborative["total_unmet"] == 0
    assert collaborative["assignment"]["A_to_B"] == 4
