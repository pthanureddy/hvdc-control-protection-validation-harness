from hvdc_validation.requirements import evaluate_scenario
from hvdc_validation.simulation import simulate_scenario
from hvdc_validation.validation import run_validation_suite


def test_nominal_scenario_has_no_trip_and_passes_requirements() -> None:
    scenario = evaluate_scenario(simulate_scenario("nominal_current_step"))
    assert not scenario.protection_events
    assert all(result.passed for result in scenario.requirement_results)


def test_fault_scenarios_record_expected_trips() -> None:
    overcurrent = simulate_scenario("overcurrent_fault")
    undervoltage = simulate_scenario("undervoltage_trip")
    assert any(event.code == "OVERCURRENT" for event in overcurrent.protection_events)
    assert any(event.code == "UNDERVOLTAGE" for event in undervoltage.protection_events)


def test_full_validation_suite_passes_all_requirements() -> None:
    summary = run_validation_suite()
    assert summary.total_requirements == 5
    assert summary.passed_requirements == 5
    assert summary.failed_requirements == 0

