
import pytest

from engine.properties import (
    get_fluid_properties,
    list_available_fluids,
)


def test_water_properties():
    props = get_fluid_properties("water", 298.15, 101325)

    assert props.name == "Water"
    assert props.density_kg_m3 == pytest.approx(997.05, rel=0.001)
    assert props.heat_capacity_J_kgK > 4000
    assert props.viscosity_Pa_s > 0
    assert props.thermal_conductivity_W_mK > 0


def test_nitrogen_properties():
    props = get_fluid_properties("nitrogen", 298.15, 101325)

    assert props.name == "Nitrogen"
    assert props.density_kg_m3 == pytest.approx(1.145, rel=0.01)
    assert props.heat_capacity_J_kgK > 1000


def test_carbon_dioxide_properties():
    props = get_fluid_properties("carbon_dioxide", 298.15, 101325)

    assert props.name == "CarbonDioxide"
    assert props.density_kg_m3 > 1.5


def test_supported_fluids_list():
    fluids = list_available_fluids()
    fluid_ids = [fluid["id"] for fluid in fluids]

    assert "water" in fluid_ids
    assert "nitrogen" in fluid_ids
    assert "methane" in fluid_ids

def test_unknown_fluid():
    with pytest.raises(ValueError):
        get_fluid_properties("unknown_fluid", 298.15, 101325)


def test_invalid_temperature():
    with pytest.raises(ValueError):
        get_fluid_properties("water", -10, 101325)


def test_invalid_pressure():
    with pytest.raises(ValueError):
        get_fluid_properties("water", 298.15, -100)
