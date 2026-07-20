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
- A controlled requirements register with discipline, priority, lifecycle status, verification method, scenario, and source attributes.
- Requirements-based validation with pass/fail evidence and a flattened verification matrix.
- Requirements-management KPIs for verification progress, pass rate, traceability coverage, priority, and approval status.
- CSV exports designed for filtering, pivoting, and visualization in Excel or Power BI, plus Markdown and JSON reports.
- Seventeen pytest checks and GitHub Actions CI for repeatable verification.

## Repository Structure

```text
hvdc_validation/
  control.py        discrete-time converter control components
  filters.py        digital signal-processing utilities
  models.py         typed validation and scenario records
  governance.py     register validation, traceability join, and KPI calculation
  data/             controlled requirements register
  protection.py     trip logic and interlocking
  requirements.py   requirement definitions and evaluators
  simulation.py     deterministic scenario simulation
  validation.py     report generation and validation suite
  cli.py            command line entry point
docs/
  architecture.md
  requirements-management-plan.md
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
Not run: 0
Traceability records: 5
Reports written to reports
```

The CLI writes:

- `reports/validation_summary.md`
- `reports/validation_results.json`
- `reports/verification_matrix.csv`
- `reports/requirements_kpis.csv`

The CSV outputs are flat, tool-neutral interchange files. They can be opened directly in Excel or imported into Power BI for project reporting. This repository does not claim an authored production Power BI report or integration with a commercial requirements-management tool.

## Requirements Management Workflow

The packaged register is the governed list of in-scope portfolio requirements. The CLI validates mandatory attributes and unique IDs, joins every active requirement to scenario evidence, rejects inconsistent mappings, and reports requirements with no verification result as `NOT_RUN`.

The current deterministic baseline contains 5 approved requirements across control, protection, and signal processing. A successful replay produces 100 percent verification progress and traceability coverage. These figures describe only the included portfolio scenarios and do not represent a customer contract or an industrial HVDC project.

See [Requirements Management Plan](docs/requirements-management-plan.md) for lifecycle, change-control, review, and KPI definitions.

## Design Boundary

- The plant model is intentionally simple and deterministic.
- The control logic is not suitable for real converter equipment.
- The protection thresholds are illustrative and configurable in code.
- The requirements are derived from the portfolio system specification, not customer or contract data.
- The value is in the engineering workflow: readable modules, fault scenarios, requirement traceability, tests, and CI.
