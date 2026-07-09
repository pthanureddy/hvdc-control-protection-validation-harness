# Validation Plan

## Requirements

| ID | Requirement | Evidence |
| --- | --- | --- |
| REQ-CCL-001 | Current order changes shall be rate limited. | Nominal scenario records max order slope. |
| REQ-CCL-002 | Nominal current control shall track the final order within tolerance. | Final tracking error is checked after settling. |
| REQ-PRT-001 | Overcurrent shall latch a trip within the allowed response window. | Overcurrent scenario records first trip time. |
| REQ-PRT-002 | Undervoltage shall latch a trip and prevent breaker close. | Undervoltage scenario checks trip state and interlock output. |
| REQ-DSP-001 | Low-pass filtering shall reduce injected measurement noise. | Noise scenario compares raw and filtered RMS error. |

## Test Strategy

- Unit tests verify controller saturation, anti-windup, rate limiting, filtering, protection latching, and interlocking.
- Scenario tests execute the full validation suite and assert that all requirements pass.
- CLI tests verify that reports are generated in both JSON and Markdown format.
- GitHub Actions runs the same tests on every push.

## Limitations

The simulation is a small deterministic model, not a physical HVDC network model. It is useful for validating software behavior and regression checks, not for equipment design or safety certification.

