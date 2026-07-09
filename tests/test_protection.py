from hvdc_validation.models import Sample
from hvdc_validation.protection import InterlockLogic, ProtectionRelay, ProtectionSettings


def make_sample(time_s: float, current: float, voltage: float = 500.0) -> Sample:
    return Sample(
        time_s=time_s,
        dc_voltage_kv=voltage,
        raw_current_ka=current,
        filtered_current_ka=current,
        current_order_ka=1.0,
        limited_order_ka=1.0,
        valve_command=0.5,
        breaker_closed=True,
    )


def test_overcurrent_trip_latches_after_debounce() -> None:
    relay = ProtectionRelay(ProtectionSettings(max_current_ka=2.0, debounce_samples=2))
    state = relay.evaluate(make_sample(0.0, 2.5), 0.005)
    assert state.tripped is False
    state = relay.evaluate(make_sample(0.005, 2.6), 0.005)
    assert state.tripped is True
    assert state.events[0].code == "OVERCURRENT"


def test_interlock_blocks_close_on_trip_or_low_voltage() -> None:
    relay = ProtectionRelay()
    relay.evaluate(make_sample(0.0, 3.0), 0.005)
    state = relay.evaluate(make_sample(0.005, 3.0), 0.005)
    interlock = InterlockLogic(min_precharge_voltage_kv=430.0)
    assert interlock.breaker_close_allowed(state, 500.0, True, True) is False
    assert interlock.breaker_close_allowed(ProtectionRelay().state, 420.0, True, True) is False

