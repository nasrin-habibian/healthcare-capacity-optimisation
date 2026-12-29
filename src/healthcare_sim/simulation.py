"""A lightweight discrete-event simulation of a two-region care pathway."""
from __future__ import annotations
from dataclasses import dataclass, field
import heapq
import itertools
import math
import numpy as np


@dataclass
class Patient:
    patient_id: int
    origin: str
    arrival: float
    inpatient_start: float | None = None
    stepdown_start: float | None = None
    completed: float | None = None
    inpatient_facility: str | None = None
    stepdown_facility: str | None = None


@dataclass
class Resource:
    name: str
    capacity: int
    busy: int = 0
    queue: list = field(default_factory=list)
    busy_area: float = 0.0
    last_update: float = 0.0
    total_wait: float = 0.0
    starts: int = 0

    def update_area(self, now: float) -> None:
        self.busy_area += self.busy * (now - self.last_update)
        self.last_update = now


class HealthcareSimulation:
    """FCFS DES with ED, inpatient, and step-down resources."""

    def __init__(self, config: dict, collaboration: bool, peak: bool = False, seed: int = 0):
        self.config = config
        self.collaboration = collaboration
        self.peak = peak
        self.rng = np.random.default_rng(seed)
        self.events = []
        self.counter = itertools.count()
        self.patient_counter = itertools.count()
        self.patients = []
        self.resources = {}
        for stage, key in [
            ("ed", "emergency_department"),
            ("inpatient", "inpatient_beds"),
            ("stepdown", "stepdown_beds"),
        ]:
            for country, capacity in config["resources"][key].items():
                self.resources[(stage, country)] = Resource(f"{stage}_{country}", int(capacity))
        self.horizon = float(config["simulation"]["horizon_days"])
        self.end_time = self.horizon + float(config["simulation"].get("drain_days", 30))
        self._generate_arrivals()

    def _schedule(self, time: float, callback, *args):
        heapq.heappush(self.events, (time, next(self.counter), callback, args))

    def _generate_arrivals(self):
        for country, rate in self.config["demand"]["arrivals_per_day"].items():
            t = 0.0
            effective_rate = float(rate) * (float(self.config["demand"].get("peak_multiplier", 1.0)) if self.peak else 1.0)
            while effective_rate > 0:
                t += float(self.rng.exponential(1.0 / effective_rate))
                if t >= self.horizon:
                    break
                patient = Patient(next(self.patient_counter), country, t)
                self.patients.append(patient)
                self._schedule(t, self._arrival, patient)

    def _duration(self, key: str) -> float:
        mean = float(self.config["service_times_days"][key])
        # Exponential durations keep the example transparent and non-negative.
        return float(self.rng.exponential(mean))

    def _resource_candidates(self, stage: str, origin: str):
        if self.collaboration:
            return [(stage, origin), (stage, "B" if origin == "A" else "A")]
        return [(stage, origin)]

    def _request(self, resource: Resource, patient: Patient, now: float, duration: float, callback):
        if resource.busy < resource.capacity:
            self._start_service(resource, patient, now, duration, callback, 0.0)
        else:
            resource.queue.append((patient, now, duration, callback))

    def _start_service(self, resource, patient, now, duration, callback, wait):
        resource.update_area(now)
        resource.busy += 1
        resource.starts += 1
        resource.total_wait += wait
        self._schedule(now + duration, self._release, resource, patient, callback)

    def _release(self, resource, patient, callback):
        now = self._current_time
        resource.update_area(now)
        resource.busy -= 1
        callback(patient, now)
        if resource.queue:
            next_patient, requested_at, duration, next_callback = resource.queue.pop(0)
            self._start_service(resource, next_patient, now, duration, next_callback, now - requested_at)

    def _arrival(self, patient):
        now = self._current_time
        ed = self.resources[("ed", patient.origin)]
        self._request(ed, patient, now, self._duration("emergency_mean"), self._ed_complete)

    def _ed_complete(self, patient, now):
        candidates = self._resource_candidates("inpatient", patient.origin)
        selected = next((self.resources[k] for k in candidates
                         if self.resources[k].busy < self.resources[k].capacity), None)
        if selected is None:
            selected = self.resources[candidates[0]]
        patient.inpatient_facility = selected.name.split("_")[1]
        self._request(selected, patient, now, self._duration("inpatient_mean"), self._inpatient_complete)

    def _inpatient_complete(self, patient, now):
        candidates = self._resource_candidates("stepdown", patient.origin)
        selected = next((self.resources[k] for k in candidates
                         if self.resources[k].busy < self.resources[k].capacity), None)
        if selected is None:
            selected = self.resources[candidates[0]]
        patient.stepdown_facility = selected.name.split("_")[1]
        patient.inpatient_start = getattr(patient, "_inpatient_start", None)
        self._request(selected, patient, now, self._duration("stepdown_mean"), self._stepdown_complete)

    def _stepdown_complete(self, patient, now):
        patient.completed = now

    def run(self) -> dict:
        # Capture stage start times when service actually begins by wrapping requests.
        # The resource's total_wait and starts provide aggregate waiting diagnostics.
        while self.events:
            time, _, callback, args = heapq.heappop(self.events)
            if time > self.end_time:
                break
            # Make event time available to callbacks that release resources.
            self._current_time = time
            callback(*args)
        for resource in self.resources.values():
            resource.update_area(self.end_time)
        completed = [p for p in self.patients if p.completed is not None]
        transfers = sum(
            p.inpatient_facility != p.origin or p.stepdown_facility != p.origin
            for p in completed
        )
        inpatient_resources = [r for (stage, _), r in self.resources.items() if stage == "inpatient"]
        stepdown_resources = [r for (stage, _), r in self.resources.items() if stage == "stepdown"]
        all_wait = sum(r.total_wait for r in self.resources.values() if r.name.startswith(("inpatient_", "stepdown_")))
        starts = sum(r.starts for r in inpatient_resources + stepdown_resources)
        return {
            "arrivals": len(self.patients),
            "completed": len(completed),
            "uncompleted": len(self.patients) - len(completed),
            "completion_rate": len(completed) / len(self.patients) if self.patients else 1.0,
            "cross_border_transfers": int(transfers),
            "transfer_rate": transfers / len(completed) if completed else 0.0,
            "mean_resource_wait_days": all_wait / starts if starts else 0.0,
            "inpatient_wait_days": sum(r.total_wait for (s, _), r in self.resources.items() if s == "inpatient") /
                                   max(1, sum(r.starts for (s, _), r in self.resources.items() if s == "inpatient")),
            "stepdown_wait_days": sum(r.total_wait for (s, _), r in self.resources.items() if s == "stepdown") /
                                  max(1, sum(r.starts for (s, _), r in self.resources.items() if s == "stepdown")),
            "inpatient_occupancy": sum(r.busy_area for (s, _), r in self.resources.items() if s == "inpatient") /
                                   max(1.0, sum(r.capacity for (s, _), r in self.resources.items() if s == "inpatient") * self.end_time),
            "stepdown_occupancy": sum(r.busy_area for (s, _), r in self.resources.items() if s == "stepdown") /
                                  max(1.0, sum(r.capacity for (s, _), r in self.resources.items() if s == "stepdown") * self.end_time),
        }


def run_simulation(config: dict, collaboration: bool, peak: bool = False, seed: int = 0) -> dict:
    return HealthcareSimulation(config, collaboration, peak, seed).run()
