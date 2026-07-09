from hvdc_validation.filters import FirstOrderLowPass, MovingRms


def test_low_pass_moves_toward_measurement_without_overshoot() -> None:
    filt = FirstOrderLowPass(time_constant_s=0.1)
    values = [filt.update(1.0, 0.01) for _ in range(20)]
    assert values[0] > 0
    assert values[-1] < 1.0
    assert values == sorted(values)


def test_moving_rms_uses_window() -> None:
    rms = MovingRms(window_size=2)
    assert rms.update(3.0) == 3.0
    assert rms.update(4.0) == 3.5355339059327378
    assert rms.update(0.0) == 2.8284271247461903

