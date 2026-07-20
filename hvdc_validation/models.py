from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Sample:
    time_s: float
    dc_voltage_kv: float
    raw_current_ka: float
    filtered_current_ka: float
    current_order_ka: float
    limited_order_ka: float
    valve_command: float
    breaker_closed: bool


@dataclass(frozen=True)
class ControlOutput:
    limited_order_ka: float
    filtered_current_ka: float
    valve_command: float
    error_ka: float
    saturated: bool


@dataclass(frozen=True)
class ProtectionEvent:
    time_s: float
    code: str
    value: float
    threshold: float
    message: str


@dataclass
class ProtectionState:
    tripped: bool = False
    events: list[ProtectionEvent] = field(default_factory=list)


@dataclass(frozen=True)
class RequirementResult:
    requirement_id: str
    passed: bool
    detail: str
    metric: float | None = None


@dataclass(frozen=True)
class RequirementRecord:
    requirement_id: str
    title: str
    discipline: str
    priority: str
    lifecycle_status: str
    verification_method: str
    scenario: str
    source: str


@dataclass(frozen=True)
class VerificationRecord:
    requirement_id: str
    title: str
    discipline: str
    priority: str
    lifecycle_status: str
    verification_method: str
    scenario: str
    source: str
    verification_status: str
    metric: float | None
    detail: str


@dataclass(frozen=True)
class RequirementKpi:
    metric: str
    value: float
    unit: str


@dataclass(frozen=True)
class ScenarioResult:
    name: str
    samples: list[Sample]
    protection_events: list[ProtectionEvent]
    requirement_results: list[RequirementResult]


@dataclass(frozen=True)
class ValidationSummary:
    scenarios: list[ScenarioResult]

    @property
    def requirement_results(self) -> list[RequirementResult]:
        results: list[RequirementResult] = []
        for scenario in self.scenarios:
            results.extend(scenario.requirement_results)
        return results

    @property
    def total_requirements(self) -> int:
        return len(self.requirement_results)

    @property
    def passed_requirements(self) -> int:
        return sum(1 for result in self.requirement_results if result.passed)

    @property
    def failed_requirements(self) -> int:
        return self.total_requirements - self.passed_requirements
