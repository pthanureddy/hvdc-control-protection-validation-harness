from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .models import ValidationSummary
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


def write_reports(summary: ValidationSummary, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "validation_results.json"
    md_path = out_dir / "validation_summary.md"

    payload = {
        "total_requirements": summary.total_requirements,
        "passed_requirements": summary.passed_requirements,
        "failed_requirements": summary.failed_requirements,
        "scenarios": [asdict(scenario) for scenario in summary.scenarios],
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    lines = [
        "# HVDC Control Protection Validation Summary",
        "",
        f"Total requirements: {summary.total_requirements}",
        f"Passed: {summary.passed_requirements}",
        f"Failed: {summary.failed_requirements}",
        "",
        "| Scenario | Requirement | Status | Detail |",
        "| --- | --- | --- | --- |",
    ]
    for scenario in summary.scenarios:
        for result in scenario.requirement_results:
            status = "PASS" if result.passed else "FAIL"
            lines.append(f"| {scenario.name} | {result.requirement_id} | {status} | {result.detail} |")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

