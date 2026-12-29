"""Configuration loading and validation."""
from pathlib import Path
import yaml


def load_config(path: str | Path) -> dict:
    with Path(path).open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    validate_config(config)
    return config


def validate_config(config: dict) -> None:
    required = {"simulation", "demand", "resources", "service_times_days"}
    missing = required.difference(config)
    if missing:
        raise ValueError(f"Missing configuration sections: {sorted(missing)}")
    horizon = config["simulation"]["horizon_days"]
    if horizon <= 0:
        raise ValueError("horizon_days must be positive")
    for section in ("inpatient_beds", "stepdown_beds", "emergency_department"):
        values = config["resources"][section]
        if any(int(v) <= 0 for v in values.values()):
            raise ValueError(f"All capacities in {section} must be positive")
