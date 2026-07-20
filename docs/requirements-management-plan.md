# Requirements Management Plan

## Purpose And Boundary

This plan defines how the portfolio harness controls requirement metadata, connects requirements to executable verification, and reports status. It demonstrates a method, not experience administering a customer contract or a commercial requirements-management database.

The requirements are derived from the repository's portfolio system specification. No vendor, customer, or proprietary project requirements are included.

## Register And Attributes

`hvdc_validation/data/requirements_register.csv` is the baseline register. Each row contains:

- a stable requirement ID;
- a concise title;
- the responsible engineering discipline;
- High, Medium, or Low priority;
- Draft, Approved, or Obsolete lifecycle status;
- the planned verification method;
- the mapped deterministic scenario;
- the requirement source.

The loader rejects missing mandatory fields, empty attributes, duplicate IDs, invalid priorities, and invalid lifecycle states. The traceability join rejects verification results without an active register entry and inconsistent requirement-to-scenario mappings.

## Lifecycle And Change Control

1. Capture a proposed requirement as `Draft` with its source, discipline, priority, and verification approach.
2. Review the wording for one testable obligation and resolve conflicts with existing requirements.
3. Add or update the evaluator and automated tests before changing the status to `Approved`.
4. Run the full validation suite and review the verification matrix, failed items, missing evidence, and KPI changes.
5. Record the approved change through version control and pull-request review.
6. Mark replaced requirements `Obsolete`; never reuse their IDs for a different obligation.

In a real project, customer approval, contract baselines, formal deviation handling, named owners, and tool access controls would be governed by the project's quality plan. Those controls are outside this repository.

## Prioritization And Coordination

Priority expresses verification attention within this portfolio scope:

- High: protection and interlocking behavior that should block progress when verification fails.
- Medium: control performance and signal-quality behavior required for the included scenarios.
- Low: useful behavior that does not block the current validation baseline.

The discipline field supports filtering and coordination across control, protection, and signal-processing work. It does not assign work to real people or teams.

## Verification Status

The reporting layer joins requirement metadata to scenario results by stable ID:

- `PASS`: evidence was produced and satisfied the evaluator.
- `FAIL`: evidence was produced but did not satisfy the evaluator.
- `NOT_RUN`: an active requirement has no result.

The flat `verification_matrix.csv` preserves requirement attributes, scenario, result, metric, and evidence detail in one row per requirement.

## KPI Definitions

`requirements_kpis.csv` contains tool-neutral metric/value/unit rows:

- `requirements_total`: non-obsolete requirements in scope;
- `requirements_approved`: active requirements approved for the baseline;
- `requirements_high_priority`: active High-priority requirements;
- `verification_passed`, `verification_failed`, `verification_not_run`: result counts;
- `verification_progress`: PASS plus FAIL results divided by active requirements;
- `verification_pass_rate`: PASS results divided by executed verification results;
- `traceability_coverage`: active requirements with a verification method and scenario mapping.

The CSV files can be filtered and pivoted in Excel or loaded into Power BI. The generated values are reproducible project statistics; they are not performance claims about an industrial program.

## Review Checklist

- Are all active requirements uniquely identified and attributable to a source?
- Is each requirement testable and assigned a realistic priority and discipline?
- Does every approved requirement have a verification method and scenario?
- Do matrix results reveal failures or missing evidence without manual reconciliation?
- Do the KPI totals reconcile with the register and matrix?
- Are limitations and customer-approval boundaries still explicit?
