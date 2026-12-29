from copy import deepcopy
from healthcare_sim.config import load_config
from healthcare_sim.simulation import run_simulation

CONFIG = load_config("configs/simulation_config.yaml")


def test_simulation_accounts_for_all_arrivals():
    result = run_simulation(deepcopy(CONFIG), collaboration=False, seed=123)
    assert result["completed"] + result["uncompleted"] == result["arrivals"]
    assert 0 <= result["completion_rate"] <= 1
    assert 0 <= result["inpatient_occupancy"] <= 1
    assert 0 <= result["stepdown_occupancy"] <= 1


def test_simulation_is_reproducible():
    first = run_simulation(deepcopy(CONFIG), collaboration=True, seed=77)
    second = run_simulation(deepcopy(CONFIG), collaboration=True, seed=77)
    assert first == second


def test_collaboration_can_create_cross_border_transfers():
    result = run_simulation(deepcopy(CONFIG), collaboration=True, peak=True, seed=4)
    assert result["cross_border_transfers"] > 0
    assert result["transfer_rate"] >= 0
