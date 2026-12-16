
import pytest

from engine.thermal_calculator import (
    HeatExchangerInput,
    calculate_lmtd,
    calculate_heat_exchanger,
)


def balanced_input():
    return HeatExchangerInput(
        hot_in=373.15,
        hot_out=333.15,
        cold_in=293.15,
        cold_out=313.15,
        hot_mass_flow=1.0,
        cold_mass_flow=8.06,
        hot_cp=4196.75,
        cold_cp=1041.37,
        overall_u=500.0,
    )


def test_lmtd():
    result = calculate_lmtd(60.0, 40.0)
    assert result == pytest.approx(49.3261, rel=1e-4)


def test_energy_balance_success():
    result = calculate_heat_exchanger(balanced_input())
    assert result["status"] == "SUCCESS"
    assert result["energy_balance_error_percent"] < 2.0


def test_energy_balance_error():
    data = balanced_input()
    data.cold_mass_flow = 1.0

    result = calculate_heat_exchanger(data)

    assert result["status"] == "ENERGY_BALANCE_ERROR"


def test_invalid_temperature():
    data = balanced_input()
    data.hot_out = data.hot_in

    with pytest.raises(ValueError):
        calculate_heat_exchanger(data)


def test_invalid_flow():
    data = balanced_input()
    data.hot_mass_flow = 0

    with pytest.raises(ValueError):
        calculate_heat_exchanger(data)
