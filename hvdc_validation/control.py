from __future__ import annotations

from dataclasses import dataclass

from .filters import FirstOrderLowPass, RateLimiter
from .models import ControlOutput


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


@dataclass(frozen=True)
class ControllerSettings:
    kp: float = 0.9
    ki: float = 8.0
    output_min: float = -1.0
    output_max: float = 1.0
    current_order_rate_ka_per_s: float = 6.0
    measurement_filter_tau_s: float = 0.025


class PIController:
    """PI controller with output saturation and conditional integration."""

    def __init__(self, kp: float, ki: float, output_min: float, output_max: float):
        if output_min >= output_max:
            raise ValueError("output_min must be lower than output_max")
        self.kp = kp
        self.ki = ki
        self.output_min = output_min
        self.output_max = output_max
        self.integral = 0.0

    def reset(self) -> None:
        self.integral = 0.0

    def update(self, reference: float, measurement: float, dt_s: float) -> tuple[float, bool, float]:
        if dt_s <= 0:
            raise ValueError("dt_s must be positive")
        error = reference - measurement
        proposed_integral = self.integral + error * dt_s
        raw_output = self.kp * error + self.ki * proposed_integral
        output = clamp(raw_output, self.output_min, self.output_max)
        saturated = output != raw_output

        if not saturated or (output == self.output_max and error < 0) or (output == self.output_min and error > 0):
            self.integral = proposed_integral

        return output, saturated, error


class ConverterControlLibrary:
    """Small converter current-control library for simulation and verification."""

    def __init__(self, settings: ControllerSettings | None = None):
        self.settings = settings or ControllerSettings()
        self.current_filter = FirstOrderLowPass(self.settings.measurement_filter_tau_s)
        self.order_limiter = RateLimiter(self.settings.current_order_rate_ka_per_s)
        self.pi = PIController(
            kp=self.settings.kp,
            ki=self.settings.ki,
            output_min=self.settings.output_min,
            output_max=self.settings.output_max,
        )

    def reset(self) -> None:
        self.current_filter.value = 0.0
        self.order_limiter.value = 0.0
        self.pi.reset()

    def step(self, current_order_ka: float, measured_current_ka: float, enabled: bool, dt_s: float) -> ControlOutput:
        filtered_current = self.current_filter.update(measured_current_ka, dt_s)

        if not enabled:
            self.order_limiter.value = 0.0
            self.pi.reset()
            return ControlOutput(
                limited_order_ka=0.0,
                filtered_current_ka=filtered_current,
                valve_command=0.0,
                error_ka=0.0,
                saturated=False,
            )

        limited_order = self.order_limiter.update(current_order_ka, dt_s)
        command, saturated, error = self.pi.update(limited_order, filtered_current, dt_s)
        return ControlOutput(
            limited_order_ka=limited_order,
            filtered_current_ka=filtered_current,
            valve_command=command,
            error_ka=error,
            saturated=saturated,
        )

