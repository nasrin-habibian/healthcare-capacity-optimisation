# Assumptions, limitations, and validation needs

## Assumptions
- Two regions, labelled A and B, represent neighbouring healthcare systems.
- Arrivals follow independent Poisson processes.
- Service durations are exponential and homogeneous within each care stage.
- Resources are pooled by stage and region.
- The queue discipline is first-come, first-served.
- Cross-border access is allowed only when a partner-region resource is immediately free.
- The demand surge multiplies both arrival rates by a common factor.

## Limitations
- No patient acuity, specialty, clinical compatibility, or prioritisation.
- No staff constraints, ambulance transport, geography, or travel-time distributions.
- No insurance, reimbursement, language, consent, data-protection, or regulatory constraints.
- No explicit hospital-to-hospital transfer delay.
- No empirical calibration or validation against real patient-level data.
- The allocation MILP is a static benchmark and is not coupled to DES events.
- The model's completion metric is affected by the finite drain period.

## Validation plan for real-world research
1. Co-design patient pathways and eligibility rules with clinical and operational partners.
2. Obtain governance approval and use appropriately anonymised, validated operational data.
3. Calibrate arrival and service distributions by specialty, acuity, and facility.
4. Compare simulated queue lengths, waiting times, occupancy, and throughput with held-out observed data.
5. Conduct face validation with domain experts and sensitivity analysis on uncertain inputs.
6. Review legal and ethical constraints before modelling cross-border transfers.
