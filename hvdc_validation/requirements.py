from __future__ import annotations

from statistics import mean

from .models import RequirementResult, ScenarioResult


def _max_order_slope(scenario: ScenarioResult) -> float:
    slopes: list[float] = []
    for previous, current in zip(scenario.samples, scenario.samples[1:]):
        dt = current.time_s - previous.time_s
        slopes.append(abs(current.limited_order_ka - previous.limited_order_ka) / dt)
    return max(slopes)


def evaluate_nominal(scenario: ScenarioResult) -> list[RequirementResult]:
    max_slope = _max_order_slope(scenario)
    final = scenario.samples[-1]
    tracking_error = abs(final.current_order_ka - final.filtered_current_ka)
    return [
        RequirementResult(
            requirement_id="REQ-CCL-001",
            passed=max_slope <= 6.05,
            detail=f"Max limited current-order slope was {max_slope:.2f} kA/s.",
            metric=max_slope,
        ),
        RequirementResult(
            requirement_id="REQ-CCL-002",
            passed=tracking_error <= 0.18 and not scenario.protection_events,
            detail=f"Final filtered-current tracking error was {tracking_error:.3f} kA.",
            metric=tracking_error,
        ),
    ]


def evaluate_overcurrent(scenario: ScenarioResult) -> list[RequirementResult]:
    event = next((item for item in scenario.protection_events if item.code == "OVERCURRENT"), None)
    first_threshold_crossing = next((sample for sample in scenario.samples if abs(sample.raw_current_ka) > 2.2), None)
    response_s = event.time_s - first_threshold_crossing.time_s if event and first_threshold_crossing else None
    passed = response_s is not None and response_s <= 0.025
    detail = "No overcurrent trip was recorded." if response_s is None else f"Overcurrent trip response was {response_s:.3f} s."
    return [
        RequirementResult(
            requirement_id="REQ-PRT-001",
            passed=passed,
            detail=detail,
            metric=response_s,
        )
    ]


def evaluate_undervoltage(scenario: ScenarioResult) -> list[RequirementResult]:
    event = next((item for item in scenario.protection_events if item.code == "UNDERVOLTAGE"), None)
    post_trip = [sample for sample in scenario.samples if sample.time_s >= 0.25]
    blocked_close = bool(post_trip) and not any(sample.breaker_closed for sample in post_trip)
    return [
        RequirementResult(
            requirement_id="REQ-PRT-002",
            passed=event is not None and blocked_close,
            detail=f"Undervoltage trip recorded={event is not None}; breaker close blocked after sag={blocked_close}.",
            metric=event.time_s if event else None,
        )
    ]


def evaluate_noise_filtering(scenario: ScenarioResult) -> list[RequirementResult]:
    steady_samples = [sample for sample in scenario.samples if sample.time_s >= 0.2]
    raw_mean = mean(sample.raw_current_ka for sample in steady_samples)
    filtered_mean = mean(sample.filtered_current_ka for sample in steady_samples)
    raw_rms_error = (mean((sample.raw_current_ka - raw_mean) ** 2 for sample in steady_samples)) ** 0.5
    filtered_rms_error = (mean((sample.filtered_current_ka - filtered_mean) ** 2 for sample in steady_samples)) ** 0.5
    reduction = 1.0 - (filtered_rms_error / raw_rms_error)
    return [
        RequirementResult(
            requirement_id="REQ-DSP-001",
            passed=reduction >= 0.30,
            detail=f"Filter reduced RMS noise by {reduction * 100:.1f} percent.",
            metric=reduction,
        )
    ]


EVALUATORS = {
    "nominal_current_step": evaluate_nominal,
    "overcurrent_fault": evaluate_overcurrent,
    "undervoltage_trip": evaluate_undervoltage,
    "noisy_measurement_filtering": evaluate_noise_filtering,
}


def evaluate_scenario(scenario: ScenarioResult) -> ScenarioResult:
    evaluator = EVALUATORS[scenario.name]
    return ScenarioResult(
        name=scenario.name,
        samples=scenario.samples,
        protection_events=scenario.protection_events,
        requirement_results=evaluator(scenario),
    )
