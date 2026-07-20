from __future__ import annotations

import csv
from pathlib import Path

from .models import (
    RequirementKpi,
    RequirementRecord,
    ValidationSummary,
    VerificationRecord,
)


REQUIRED_FIELDS = {
    "requirement_id",
    "title",
    "discipline",
    "priority",
    "lifecycle_status",
    "verification_method",
    "scenario",
    "source",
}
ALLOWED_PRIORITIES = {"High", "Medium", "Low"}
ALLOWED_LIFECYCLE_STATUSES = {"Draft", "Approved", "Obsolete"}


def default_register_path() -> Path:
    return Path(__file__).parent / "data" / "requirements_register.csv"


def load_requirement_register(path: Path | None = None) -> list[RequirementRecord]:
    register_path = path or default_register_path()
    with register_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing_fields = REQUIRED_FIELDS.difference(reader.fieldnames or [])
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError(f"Requirement register is missing fields: {missing}")
        records = [
            RequirementRecord(**{field: (row[field] or "").strip() for field in REQUIRED_FIELDS})
            for row in reader
        ]

    if not records:
        raise ValueError("Requirement register must contain at least one record.")

    identifiers = [record.requirement_id for record in records]
    duplicates = sorted({item for item in identifiers if identifiers.count(item) > 1})
    if duplicates:
        raise ValueError(f"Requirement register contains duplicate IDs: {', '.join(duplicates)}")

    for record in records:
        if not all(getattr(record, field) for field in REQUIRED_FIELDS):
            raise ValueError(f"Requirement {record.requirement_id or '<missing>'} contains an empty field.")
        if record.priority not in ALLOWED_PRIORITIES:
            raise ValueError(f"Requirement {record.requirement_id} has invalid priority {record.priority!r}.")
        if record.lifecycle_status not in ALLOWED_LIFECYCLE_STATUSES:
            raise ValueError(
                f"Requirement {record.requirement_id} has invalid lifecycle status {record.lifecycle_status!r}."
            )

    if not any(record.lifecycle_status != "Obsolete" for record in records):
        raise ValueError("Requirement register must contain at least one active record.")

    return records


def build_verification_matrix(
    records: list[RequirementRecord], summary: ValidationSummary
) -> list[VerificationRecord]:
    results_by_id = {}
    scenario_by_id = {}
    for scenario in summary.scenarios:
        for result in scenario.requirement_results:
            if result.requirement_id in results_by_id:
                raise ValueError(f"Duplicate verification result for {result.requirement_id}.")
            results_by_id[result.requirement_id] = result
            scenario_by_id[result.requirement_id] = scenario.name

    active_records = [record for record in records if record.lifecycle_status != "Obsolete"]
    active_ids = {record.requirement_id for record in active_records}
    unexpected_results = sorted(set(results_by_id).difference(active_ids))
    if unexpected_results:
        raise ValueError(f"Verification results are not registered: {', '.join(unexpected_results)}")

    matrix: list[VerificationRecord] = []
    for record in active_records:
        result = results_by_id.get(record.requirement_id)
        if result is not None and scenario_by_id[record.requirement_id] != record.scenario:
            raise ValueError(
                f"Requirement {record.requirement_id} maps to {record.scenario}, "
                f"but verification ran in {scenario_by_id[record.requirement_id]}."
            )
        status = "NOT_RUN" if result is None else ("PASS" if result.passed else "FAIL")
        matrix.append(
            VerificationRecord(
                requirement_id=record.requirement_id,
                title=record.title,
                discipline=record.discipline,
                priority=record.priority,
                lifecycle_status=record.lifecycle_status,
                verification_method=record.verification_method,
                scenario=record.scenario,
                source=record.source,
                verification_status=status,
                metric=result.metric if result else None,
                detail=result.detail if result else "No verification result was produced.",
            )
        )
    return matrix


def calculate_requirement_kpis(
    records: list[RequirementRecord], matrix: list[VerificationRecord]
) -> list[RequirementKpi]:
    active_records = [record for record in records if record.lifecycle_status != "Obsolete"]
    total = len(active_records)
    approved = sum(record.lifecycle_status == "Approved" for record in active_records)
    high_priority = sum(record.priority == "High" for record in active_records)
    passed = sum(row.verification_status == "PASS" for row in matrix)
    failed = sum(row.verification_status == "FAIL" for row in matrix)
    not_run = sum(row.verification_status == "NOT_RUN" for row in matrix)
    verified = passed + failed
    traceable = sum(bool(record.verification_method and record.scenario) for record in active_records)

    def percentage(numerator: int, denominator: int) -> float:
        return round(100.0 * numerator / denominator, 1) if denominator else 0.0

    return [
        RequirementKpi("requirements_total", float(total), "count"),
        RequirementKpi("requirements_approved", float(approved), "count"),
        RequirementKpi("requirements_high_priority", float(high_priority), "count"),
        RequirementKpi("verification_passed", float(passed), "count"),
        RequirementKpi("verification_failed", float(failed), "count"),
        RequirementKpi("verification_not_run", float(not_run), "count"),
        RequirementKpi("verification_progress", percentage(verified, total), "percent"),
        RequirementKpi("verification_pass_rate", percentage(passed, verified), "percent"),
        RequirementKpi("traceability_coverage", percentage(traceable, total), "percent"),
    ]
