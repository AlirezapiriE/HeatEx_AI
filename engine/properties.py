
from dataclasses import dataclass
from CoolProp.CoolProp import PropsSI


@dataclass
class FluidProperties:
    name: str
    temperature_K: float
    pressure_Pa: float
    density_kg_m3: float
    heat_capacity_J_kgK: float
    viscosity_Pa_s: float
    thermal_conductivity_W_mK: float
    source: str
    data_status: str


SUPPORTED_FLUIDS = {
    "water": "Water",
    "steam": "Water",
    "nitrogen": "Nitrogen",
    "oxygen": "Oxygen",
    "hydrogen": "Hydrogen",
    "carbon_dioxide": "CarbonDioxide",
    "methane": "Methane",
    "ethane": "Ethane",
    "propane": "Propane",
    "ammonia": "Ammonia",
    "argon": "Argon",
    "helium": "Helium",
    "R134a": "R134a",
}


def get_fluid_properties(
    fluid_id: str,
    temperature_K: float,
    pressure_Pa: float
) -> FluidProperties:

    if fluid_id not in SUPPORTED_FLUIDS:
        raise ValueError(
            f"Fluid '{fluid_id}' is not supported."
        )

    if temperature_K <= 0:
        raise ValueError("Temperature must be above absolute zero.")

    if pressure_Pa <= 0:
        raise ValueError("Pressure must be positive.")

    fluid_name = SUPPORTED_FLUIDS[fluid_id]

    try:
        density = PropsSI(
            "D", "T", temperature_K,
            "P", pressure_Pa, fluid_name
        )

        cp = PropsSI(
            "C", "T", temperature_K,
            "P", pressure_Pa, fluid_name
        )

        viscosity = PropsSI(
            "V", "T", temperature_K,
            "P", pressure_Pa, fluid_name
        )

        conductivity = PropsSI(
            "L", "T", temperature_K,
            "P", pressure_Pa, fluid_name
        )

    except Exception as error:
        raise ValueError(
            f"Property calculation failed for {fluid_name}: {error}"
        ) from error

    return FluidProperties(
        name=fluid_name,
        temperature_K=temperature_K,
        pressure_Pa=pressure_Pa,
        density_kg_m3=density,
        heat_capacity_J_kgK=cp,
        viscosity_Pa_s=viscosity,
        thermal_conductivity_W_mK=conductivity,
        source="CoolProp 8.1.0",
        data_status="CALCULATED"
    )


def list_available_fluids() -> list:
    return [
        {"id": fluid_id, "name": fluid_name}
        for fluid_id, fluid_name in SUPPORTED_FLUIDS.items()
    ]
