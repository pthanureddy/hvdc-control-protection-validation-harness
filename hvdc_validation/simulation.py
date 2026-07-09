from __future__ import annotations

from dataclasses import dataclass
from math import sin, tau

from .control import ConverterControlLibrary
from .models import Sample, ScenarioResult
from .protection import InterlockLogic, ProtectionRelay


@dataclass(frozen=True)
class SimulationConfig:
    dt_s: float = 0.005
    duration_s: float = 0.8
    nominal_voltage_kv: float = 500.0
    plant_tau_s: float = 0.05
    current_gain_ka: float = 2.0


class ConverterPlant:
    """Simplified first-order converter current plant."""

    def __init__(self, config: SimulationConfig):
        self.config = config
        self.current_ka = 0.0

    def step(self, valve_command: float, forced_current_ka: float, voltage_offset_kv: float, dt_s: float) -> tuple[float, float]:
        target_current = self.config.current_gain_ka * valve_command + forced_current_ka
        self.current_ka += (target_current - self.current_ka) * (dt_s / self.config.plant_tau_s)
        dc_voltage = self.config.nominal_voltage_kv - 8.0 * abs(self.current_ka) + voltage_offset_kv
        return self.current_ka, dc_voltage


def _noise(time_s: float, amplitude_ka: float) -> float:
    return amplitude_ka * sin(tau * 95.0 * time_s) + 0.35 * amplitude_ka * sin(tau * 37.0 * time_s)


def simulate_scenario(name: str) -> ScenarioResult:
    config = SimulationConfig()
    plant = ConverterPlant(config)
    control = ConverterControlLibrary()
    relay = ProtectionRelay()
    interlock = InterlockLogic()
    samples: list[Sample] = []

    steps = int(config.duration_s / config.dt_s)
    for step in range(steps):
        time_s = round(step * config.dt_s, 6)
        order = 1.2 if time_s >= 0.08 else 0.0
        forced_current = 0.0
        voltage_offset = 0.0
        measurement_noise = 0.0
        auxiliary_power = True
        operator_enable = True

        if name == "overcurrent_fault" and time_s >= 0.28:
            forced_current = 3.0
        if name == "undervoltage_trip" and time_s >= 0.22:
            voltage_offset = -95.0
        if name == "noisy_measurement_filtering":
            measurement_noise = _noise(time_s, 0.28)

        previous_raw_current = plant.current_ka + forced_current + measurement_noise
        protection_snapshot = relay.state
        close_allowed = interlock.breaker_close_allowed(
            protection_state=protection_snapshot,
            dc_voltage_kv=config.nominal_voltage_kv + voltage_offset,
            auxiliary_power_available=auxiliary_power,
            operator_enable=operator_enable,
        )
        control_output = control.step(
            current_order_ka=order,
            measured_current_ka=previous_raw_current,
            enabled=close_allowed,
            dt_s=config.dt_s,
        )
        plant_current, dc_voltage = plant.step(
            valve_command=control_output.valve_command,
            forced_current_ka=forced_current,
            voltage_offset_kv=voltage_offset,
            dt_s=config.dt_s,
        )
        raw_current = plant_current + measurement_noise
        sample = Sample(
            time_s=time_s,
            dc_voltage_kv=dc_voltage,
            raw_current_ka=raw_current,
            filtered_current_ka=control_output.filtered_current_ka,
            current_order_ka=order,
            limited_order_ka=control_output.limited_order_ka,
            valve_command=control_output.valve_command,
            breaker_closed=close_allowed,
        )
        relay.evaluate(sample, config.dt_s)
        samples.append(sample)

    return ScenarioResult(name=name, samples=samples, protection_events=list(relay.state.events), requirement_results=[])

