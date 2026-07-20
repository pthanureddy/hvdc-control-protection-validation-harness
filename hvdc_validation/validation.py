from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path

from .governance import build_verification_matrix, calculate_requirement_kpis
from .models import RequirementRecord, ValidationSummary
from .requirements import evaluate_scenario
from .simulation import simulate_scenario


SCENARIOS = [
    "nominal_current_step",
    "overcurrent_fault",
    "undervoltage_trip",
    "noisy_measurement_filtering",
]


def run_validation_suite() -> ValidationSummary:
    scenarios = [evaluate_scenario(simulate_scenario(name)) for name in SCENARIOS]
    return ValidationSummary(scenarios=scenarios)


def write_reports(
    summary: ValidationSummary, out_dir: Path, requirement_register: list[RequirementRecord]
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "validation_results.json"
    md_path = out_dir / "validation_summary.md"
    matrix_csv_path = out_dir / "verification_matrix.csv"
    kpi_csv_path = out_dir / "requirements_kpis.csv"

    matrix = build_verification_matrix(requirement_register, summary)
    kpis = calculate_requirement_kpis(requirement_register, matrix)
    passed = sum(row.verification_status == "PASS" for row in matrix)
    failed = sum(row.verification_status == "FAIL" for row in matrix)
    not_run = sum(row.verification_status == "NOT_RUN" for row in matrix)

    payload = {
        "total_requirements": len(matrix),
        "passed_requirements": passed,
        "failed_requirements": failed,
        "not_run_requirements": not_run,
        "requirements": [asdict(record) for record in requirement_register],
        "verification_matrix": [asdict(row) for row in matrix],
        "requirements_kpis": [asdict(kpi) for kpi in kpis],
        "scenarios": [asdict(scenario) for scenario in summary.scenarios],
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    lines = [
        "# HVDC Control Protection Validation Summary",
        "",
        f"Total requirements: {len(matrix)}",
        f"Passed: {passed}",
        f"Failed: {failed}",
        f"Not run: {not_run}",
        "",
        "## Requirements management KPIs",
        "",
        "| KPI | Value | Unit |",
        "| --- | ---: | --- |",
    ]
    for kpi in kpis:
        lines.append(f"| {kpi.metric} | {kpi.value:g} | {kpi.unit} |")
    lines.extend(
        [
            "",
            "## Verification matrix",
            "",
            "| Requirement | Discipline | Priority | Scenario | Status | Detail |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in matrix:
        lines.append(
            f"| {row.requirement_id} | {row.discipline} | {row.priority} | "
            f"{row.scenario} | {row.verification_status} | {row.detail} |"
        )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    with matrix_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(asdict(matrix[0]).keys()))
        writer.writeheader()
        writer.writerows(asdict(row) for row in matrix)

    with kpi_csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["metric", "value", "unit"])
        writer.writeheader()
        writer.writerows(asdict(kpi) for kpi in kpis)
