from pathlib import Path

import pytest

from hvdc_validation.governance import (
    build_verification_matrix,
    calculate_requirement_kpis,
    load_requirement_register,
)
from hvdc_validation.validation import run_validation_suite


def test_default_register_contains_unique_approved_requirements() -> None:
    records = load_requirement_register()
    assert len(records) == 5
    assert len({record.requirement_id for record in records}) == 5
    assert all(record.lifecycle_status == "Approved" for record in records)


def test_verification_matrix_joins_register_to_scenario_results() -> None:
    matrix = build_verification_matrix(load_requirement_register(), run_validation_suite())
    assert len(matrix) == 5
    assert all(row.verification_status == "PASS" for row in matrix)
    assert {row.discipline for row in matrix} == {"Control", "Protection", "Signal Processing"}


def test_requirement_kpis_report_complete_traceability() -> None:
    records = load_requirement_register()
    matrix = build_verification_matrix(records, run_validation_suite())
    kpis = {kpi.metric: kpi.value for kpi in calculate_requirement_kpis(records, matrix)}
    assert kpis["requirements_total"] == 5
    assert kpis["verification_progress"] == 100.0
    assert kpis["verification_pass_rate"] == 100.0
    assert kpis["traceability_coverage"] == 100.0


def test_duplicate_requirement_ids_are_rejected(tmp_path: Path) -> None:
    register = tmp_path / "requirements.csv"
    register.write_text(
        "requirement_id,title,discipline,priority,lifecycle_status,verification_method,scenario,source\n"
        "REQ-001,First,Control,High,Approved,Scenario,nominal_current_step,Specification\n"
        "REQ-001,Second,Control,High,Approved,Scenario,nominal_current_step,Specification\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate IDs"):
        load_requirement_register(register)


def test_incorrect_scenario_mapping_is_rejected(tmp_path: Path) -> None:
    source = Path(__file__).parents[1] / "hvdc_validation" / "data" / "requirements_register.csv"
    register = tmp_path / "requirements.csv"
    register.write_text(
        source.read_text(encoding="utf-8").replace(
            "REQ-PRT-001,Latch overcurrent trip within response window,Protection,High,Approved,Fault-injection scenario,overcurrent_fault",
            "REQ-PRT-001,Latch overcurrent trip within response window,Protection,High,Approved,Fault-injection scenario,undervoltage_trip",
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="verification ran"):
        build_verification_matrix(load_requirement_register(register), run_validation_suite())
