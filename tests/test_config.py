import pytest
from healthcare_sim.config import validate_config


def test_invalid_horizon_is_rejected():
    config = {
        "simulation": {"horizon_days": 0},
        "demand": {}, "resources": {
            "inpatient_beds": {"A": 1},
            "stepdown_beds": {"A": 1},
            "emergency_department": {"A": 1},
        },
        "service_times_days": {},
    }
    with pytest.raises(ValueError):
        validate_config(config)
