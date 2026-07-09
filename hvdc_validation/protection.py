from __future__ import annotations

from dataclasses import dataclass

from .models import ProtectionEvent, ProtectionState, Sample


@dataclass(frozen=True)
class ProtectionSettings:
    max_current_ka: float = 2.2
    min_voltage_kv: float = 450.0
    max_voltage_kv: float = 550.0
    max_current_rate_ka_per_s: float = 18.0
    debounce_samples: int = 2


class ProtectionRelay:
    """Latching protection relay for simplified HVDC validation scenarios."""

    def __init__(self, settings: ProtectionSettings | None = None):
        self.settings = settings or ProtectionSettings()
        self.state = ProtectionState()
        self._counters: dict[str, int] = {
            "OVERCURRENT": 0,
            "UNDERVOLTAGE": 0,
            "OVERVOLTAGE": 0,
            "CURRENT_RATE": 0,
        }
        self._previous_current: float | None = None

    def reset(self) -> None:
        self.state = ProtectionState()
        for key in self._counters:
            self._counters[key] = 0
        self._previous_current = None

    def evaluate(self, sample: Sample, dt_s: float) -> ProtectionState:
        if dt_s <= 0:
            raise ValueError("dt_s must be positive")

        current_rate = 0.0
        if self._previous_current is not None:
            current_rate = abs(sample.raw_current_ka - self._previous_current) / dt_s
        self._previous_current = sample.raw_current_ka

        conditions = {
            "OVERCURRENT": (abs(sample.raw_current_ka), self.settings.max_current_ka, abs(sample.raw_current_ka) > self.settings.max_current_ka),
            "UNDERVOLTAGE": (sample.dc_voltage_kv, self.settings.min_voltage_kv, sample.dc_voltage_kv < self.settings.min_voltage_kv),
            "OVERVOLTAGE": (sample.dc_voltage_kv, self.settings.max_voltage_kv, sample.dc_voltage_kv > self.settings.max_voltage_kv),
            "CURRENT_RATE": (current_rate, self.settings.max_current_rate_ka_per_s, current_rate > self.settings.max_current_rate_ka_per_s),
        }

        for code, (value, threshold, active) in conditions.items():
            self._counters[code] = self._counters[code] + 1 if active else 0
            if self._counters[code] >= self.settings.debounce_samples:
                self._latch(sample.time_s, code, value, threshold)

        return ProtectionState(tripped=self.state.tripped, events=list(self.state.events))

    def _latch(self, time_s: float, code: str, value: float, threshold: float) -> None:
        if self.state.tripped and any(event.code == code for event in self.state.events):
            return
        self.state.tripped = True
        self.state.events.append(
            ProtectionEvent(
                time_s=time_s,
                code=code,
                value=value,
                threshold=threshold,
                message=f"{code} trip latched",
            )
        )


class InterlockLogic:
    """Breaker close permissive logic based on protection and auxiliary state."""

    def __init__(self, min_precharge_voltage_kv: float = 430.0):
        self.min_precharge_voltage_kv = min_precharge_voltage_kv

    def breaker_close_allowed(
        self,
        protection_state: ProtectionState,
        dc_voltage_kv: float,
        auxiliary_power_available: bool,
        operator_enable: bool,
    ) -> bool:
        return (
            operator_enable
            and auxiliary_power_available
            and not protection_state.tripped
            and dc_voltage_kv >= self.min_precharge_voltage_kv
        )

