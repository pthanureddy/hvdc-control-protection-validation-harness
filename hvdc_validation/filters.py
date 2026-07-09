from __future__ import annotations

from collections import deque
from math import sqrt


class FirstOrderLowPass:
    """Discrete first-order low-pass filter using a time constant."""

    def __init__(self, time_constant_s: float, initial_value: float = 0.0):
        if time_constant_s <= 0:
            raise ValueError("time_constant_s must be positive")
        self.time_constant_s = time_constant_s
        self.value = initial_value

    def update(self, measurement: float, dt_s: float) -> float:
        if dt_s <= 0:
            raise ValueError("dt_s must be positive")
        alpha = dt_s / (self.time_constant_s + dt_s)
        self.value = self.value + alpha * (measurement - self.value)
        return self.value


class RateLimiter:
    """Limits command slope in engineering units per second."""

    def __init__(self, max_delta_per_s: float, initial_value: float = 0.0):
        if max_delta_per_s <= 0:
            raise ValueError("max_delta_per_s must be positive")
        self.max_delta_per_s = max_delta_per_s
        self.value = initial_value

    def update(self, target: float, dt_s: float) -> float:
        if dt_s <= 0:
            raise ValueError("dt_s must be positive")
        max_delta = self.max_delta_per_s * dt_s
        delta = max(-max_delta, min(max_delta, target - self.value))
        self.value += delta
        return self.value


class MovingRms:
    """Moving RMS calculator for deterministic signal quality checks."""

    def __init__(self, window_size: int):
        if window_size < 1:
            raise ValueError("window_size must be at least 1")
        self.values: deque[float] = deque(maxlen=window_size)

    def update(self, value: float) -> float:
        self.values.append(value)
        return sqrt(sum(item * item for item in self.values) / len(self.values))

