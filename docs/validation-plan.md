# Validation Plan

## Requirements Baseline

The machine-readable source is `hvdc_validation/data/requirements_register.csv`. It carries the requirement ID, title, engineering discipline, priority, lifecycle status, verification method, scenario, and source. The table below is a readable summary.

| ID | Discipline | Priority | Requirement | Evidence |
| --- | --- | --- | --- | --- |
| REQ-CCL-001 | Control | Medium | Current order changes shall be rate limited. | Nominal scenario records max order slope. |
| REQ-CCL-002 | Control | Medium | Nominal current control shall track the final order within tolerance. | Final tracking error is checked after settling. |
| REQ-PRT-001 | Protection | High | Overcurrent shall latch a trip within the allowed response window. | Overcurrent scenario records first trip time. |
| REQ-PRT-002 | Protection | High | Undervoltage shall latch a trip and prevent breaker close. | Undervoltage scenario checks trip state and interlock output. |
| REQ-DSP-001 | Signal Processing | Medium | Low-pass filtering shall reduce injected measurement noise. | Noise scenario compares raw and filtered RMS error. |

## Test Strategy

- Unit tests verify controller saturation, anti-windup, rate limiting, filtering, protection latching, and interlocking.
- Scenario tests execute the full validation suite and assert that all requirements pass.
- Governance tests reject duplicate IDs and inconsistent requirement-to-scenario mappings, then verify the matrix and KPI calculations.
- CLI tests verify that JSON, Markdown, verification-matrix CSV, and KPI CSV reports are generated.
- GitHub Actions runs the same tests on every push.

## Entry and Exit Criteria

- Entry: all active register rows contain mandatory attributes and unique IDs.
- Entry: every verification result maps to one non-obsolete registered requirement.
- Exit: all approved requirements have a verification result, no result fails, and traceability coverage is 100 percent.
- A `NOT_RUN` or `FAIL` result remains visible in the reports and causes the CLI to report incomplete or failed verification evidence.

## Limitations

The simulation is a small deterministic model, not a physical HVDC network model. It is useful for validating software behavior and regression checks, not for equipment design or safety certification.
