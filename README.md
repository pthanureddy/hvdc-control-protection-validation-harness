# HVDC Control Protection Validation Harness

Requirements-based validation harness for simplified HVDC converter control and protection logic. The project models the kind of software concerns found around converter control, protection, sequence and interlocking, signal conditioning, simulation, and verification.

This is a portfolio engineering project. It is not a vendor HVDC implementation and does not contain proprietary Hitachi Energy information. The goal is to show maintainable control-software structure, deterministic tests, and traceable validation evidence.

## What It Demonstrates

- Discrete-time PI current control with output saturation and anti-windup behavior.
- Rate-limited current order handling for safe command transitions.
- Signal-processing components for low-pass filtering and RMS calculation.
- Protection logic for overcurrent, undervoltage, and high current-rate events.
- Latching trip behavior and sequence/interlocking checks before breaker close.
- Deterministic simulation scenarios for nominal control and fault conditions.
- Requirements-based validation with pass/fail evidence and Markdown/JSON reports.
- Pytest coverage and GitHub Actions CI for repeatable verification.

## Repository Structure

```text
hvdc_validation/
  control.py        discrete-time converter control components
  filters.py        digital signal-processing utilities
  models.py         typed validation and scenario records
  protection.py     trip logic and interlocking
  requirements.py   requirement definitions and evaluators
  simulation.py     deterministic scenario simulation
  validation.py     report generation and validation suite
  cli.py            command line entry point
docs/
  architecture.md
  validation-plan.md
examples/
  scenarios.json
tests/
  pytest suite
```

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m pytest
hvdc-validate --out-dir reports
```

On macOS or Linux, activate with `source .venv/bin/activate`.

## Example Validation Output

```text
Total requirements: 5
Passed: 5
Failed: 0
Reports written to reports
```

The CLI writes:

- `reports/validation_summary.md`
- `reports/validation_results.json`

## Design Boundary

- The plant model is intentionally simple and deterministic.
- The control logic is not suitable for real converter equipment.
- The protection thresholds are illustrative and configurable in code.
- The value is in the engineering workflow: readable modules, fault scenarios, requirement traceability, tests, and CI.

