from hvdc_validation.control import ConverterControlLibrary, PIController
from hvdc_validation.filters import RateLimiter


def test_rate_limiter_caps_current_order_slope() -> None:
    limiter = RateLimiter(max_delta_per_s=2.0)
    assert limiter.update(10.0, 0.1) == 0.2
    assert limiter.update(10.0, 0.1) == 0.4


def test_pi_controller_saturates_and_recovers() -> None:
    controller = PIController(kp=10.0, ki=20.0, output_min=-1.0, output_max=1.0)
    output, saturated, _ = controller.update(reference=2.0, measurement=0.0, dt_s=0.01)
    assert output == 1.0
    assert saturated is True
    output, saturated, _ = controller.update(reference=0.0, measurement=0.05, dt_s=0.01)
    assert output < 0
    assert saturated is False


def test_converter_control_disables_output_when_not_enabled() -> None:
    control = ConverterControlLibrary()
    enabled = control.step(1.0, 0.0, True, 0.01)
    disabled = control.step(1.0, 0.2, False, 0.01)
    assert enabled.valve_command != 0
    assert disabled.valve_command == 0
    assert disabled.limited_order_ka == 0
