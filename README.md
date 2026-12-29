# Cross-Border Healthcare Capacity Planning and Patient Flow Optimisation
![Automated Tests](https://github.com/nasrin-habibian/healthcare-capacity-optimisation/actions/workflows/tests.yml/badge.svg)
**A reproducible simulation-based framework for collaborative healthcare resource allocation.**

This research portfolio project studies how two neighbouring healthcare systems can coordinate hospital and step-down capacity when demand is variable and resources are constrained. It combines a discrete-event simulation (DES), a mixed-integer capacity-allocation model, and scenario-based experiments.

> **Data and scope.** All demand, capacity, travel-cost, and service-time inputs in this repository are synthetic and illustrative. The model is not calibrated to Germany, the Netherlands, or any real healthcare provider. It is a methodological prototype, not a clinical or operational decision-support system.

## Research questions

1. Under the assumptions represented here, how does cross-border capacity sharing affect patient waiting time and unmet demand?
2. How sensitive are the results to a demand surge?
3. What trade-offs arise between shorter waits, transfers, and use of partner-country capacity?

## Methods

- **Discrete-event simulation:** patient arrivals, emergency department service, inpatient admission, discharge, and step-down/aftercare.
- **Capacity allocation:** integer optimisation assigns origin-country demand to facilities while respecting capacity and transfer eligibility.
- **Scenario analysis:** independent operation, cross-border collaboration, and peak demand.
- **Uncertainty:** repeated replications with independent random seeds; results are reported as means and standard deviations.

The event engine uses Python's `heapq` event queue and explicit resource queues. The allocation model is solved with `scipy.optimize.milp` (HiGHS).

## Repository layout

```text
configs/       Model parameters
data/          Data documentation and optional generated inputs
docs/          Mathematical formulation, methodology, assumptions
experiments/   Reproducible experiment entry points
results/       Generated CSV tables and figures
src/           Simulation, optimisation, metrics, and plotting modules
tests/         Unit and reproducibility tests
```

## Quick start

Python 3.10 or newer is required.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -e ".[dev]"
pytest
python experiments/run_all.py
```

The experiment runner writes:
- `results/tables/replication_results.csv`
- `results/tables/scenario_summary.csv`
- `results/figures/scenario_comparison.png`
- `results/figures/waiting_time_distribution.png`

Run a single experiment:

```bash
python experiments/run_all.py --replications 20 --days 45 --seed 2026
```

## Model overview

Two origin populations (A and B) generate patient arrivals. Each patient receives emergency department service, waits for an inpatient bed, occupies that bed for a length of stay, then waits for and occupies a step-down bed. Each resource has a finite capacity and a first-come, first-served queue.

Under **independent operation**, patients can use facilities in their country of origin only. Under **collaboration**, a patient may use the partner country's inpatient or step-down facility when a compatible bed is immediately available. This is a deliberately transparent transfer rule; it does not represent clinical eligibility or real-world cross-border regulation.

The optimisation component solves a daily integer allocation problem. It allocates demand from each origin to facilities, minimising travel penalty and a large unmet-demand penalty subject to demand-balance and facility-capacity constraints.

## Key outputs

| Metric | Definition |
|---|---|
| Mean total waiting time | Mean time from arrival until inpatient admission plus step-down wait |
| Inpatient waiting time | Time from ED completion until an inpatient bed starts |
| Step-down waiting time | Time from inpatient discharge until step-down service starts |
| Unmet demand | Patients not admitted before the simulation drain period ends |
| Cross-border transfers | Patients assigned to a facility in the partner country |
| Occupancy | Time-weighted resource utilisation over the simulated period |

## Interpretation

The simulation and allocation model answer related but different questions:
- The DES captures queues and time-dependent resource contention.
- The MILP provides a static daily allocation benchmark under known demand and capacity.

They should not be interpreted as interchangeable. The optimisation model does not currently feed decisions dynamically into the DES. That integration is a natural extension for a follow-on research study.

## Reproducibility

- Randomness is controlled by an explicit seed.
- Replications use deterministic, distinct seeds.
- Tests cover resource queues, allocation feasibility, demand balance, and repeatability.
- All results are generated by the code; no empirical outcome is hard-coded.

## Limitations

This is a deliberately simplified two-region model. It omits triage acuity, clinical pathways, specialty-specific beds, staff rosters, ambulance routing, insurance and reimbursement rules, language constraints, legal eligibility, patient preferences, and feedback from real hospital operations. The model assumes homogeneous patients and facilities within each country. The synthetic parameters are illustrative rather than evidence-based.

## Responsible use

Do not use this model to make decisions about real patients, hospitals, staffing, or public policy. Any real-world application would require domain-expert validation, local data governance, clinical safety review, legal analysis, and calibration against observed operational data.

## Citation

If you use or adapt this repository, cite it as:

> Habibian Dehkordi, N. (2026). *Cross-Border Healthcare Capacity Planning and Patient Flow Optimisation* [Software repository].

Replace the citation details if the repository is renamed or the publication year changes.
