from dataclasses import dataclass
from math import isfinite, log, sqrt, pi

from engine.properties import get_fluid_properties


@dataclass
class HeatExchangerInput:
    hot_in: float
    hot_out: float
    cold_in: float
    cold_out: float
    hot_mass_flow: float
    cold_mass_flow: float
    hot_cp: float
    cold_cp: float
    overall_u: float
    correction_factor: float = 1.0
    fouling_resistance: float = 0.0
    tube_od: float = 0.01905
    tube_length: float = 5.0
    tube_passes: int = 2


def calculate_lmtd(dt1: float, dt2: float) -> float:
    if not isfinite(dt1) or not isfinite(dt2):
        raise ValueError("Temperature differences must be finite.")
    if dt1 <= 0 or dt2 <= 0:
        raise ValueError("Temperature differences must be positive.")
    if abs(dt1 - dt2) < 1e-10:
        return (dt1 + dt2) / 2.0
    return (dt1 - dt2) / log(dt1 / dt2)


def calculate_lmtd_correction_factor(
    hot_in: float,
    hot_out: float,
    cold_in: float,
    cold_out: float,
    shell_passes: int = 1,
) -> float:
    if shell_passes != 1:
        raise ValueError("Only one shell pass is supported.")
    if hot_in <= hot_out or cold_out <= cold_in:
        raise ValueError("Invalid temperature arrangement.")
    if hot_out <= cold_in:
        raise ValueError("Temperature cross or zero terminal difference.")

    p = (cold_out - cold_in) / (hot_in - cold_in)
    r = (hot_in - hot_out) / (cold_out - cold_in)
    if not 0 < p < 1:
        raise ValueError("Invalid P parameter.")

    s = sqrt(r * r + 1.0)
    denominator = log(
        (2.0 - p * (r + 1.0 - s)) /
        (2.0 - p * (r + 1.0 + s))
    )

    if abs(r - 1.0) < 1e-7:
        numerator = sqrt(2.0) * p / (1.0 - p)
        factor = numerator / denominator
    else:
        numerator = log((1.0 - p) / (1.0 - p * r))
        factor = (s / (r - 1.0)) * numerator / denominator

    if not isfinite(factor) or not 0.0 < factor <= 1.0:
        raise ValueError("Correction factor outside physical range.")
    return factor


def calculate_heat_exchanger(data: HeatExchangerInput) -> dict:
    values = (
        data.hot_in, data.hot_out, data.cold_in, data.cold_out,
        data.hot_mass_flow, data.cold_mass_flow, data.hot_cp,
        data.cold_cp, data.overall_u, data.correction_factor,
        data.fouling_resistance, data.tube_od, data.tube_length,
    )
    if not all(isfinite(value) for value in values):
        raise ValueError("All inputs must be finite numbers.")
    if data.hot_in <= data.hot_out:
        raise ValueError("Hot fluid inlet must be hotter than outlet.")
    if data.cold_out <= data.cold_in:
        raise ValueError("Cold fluid outlet must be hotter than inlet.")
    if data.hot_out <= data.cold_in:
        raise ValueError("Temperature cross or zero terminal difference.")
    if min(
        data.hot_mass_flow, data.cold_mass_flow, data.hot_cp,
        data.cold_cp, data.overall_u, data.tube_od, data.tube_length,
    ) <= 0:
        raise ValueError("Flow, Cp, U and tube dimensions must be positive.")
    if not 0.0 < data.correction_factor <= 1.0:
        raise ValueError("Correction factor must be between 0 and 1.")
    if data.fouling_resistance < 0:
        raise ValueError("Fouling resistance cannot be negative.")
    if data.tube_passes < 1:
        raise ValueError("Tube passes must be at least one.")

    q_hot = data.hot_mass_flow * data.hot_cp * (data.hot_in - data.hot_out)
    q_cold = data.cold_mass_flow * data.cold_cp * (data.cold_out - data.cold_in)
    average_q = (q_hot + q_cold) / 2.0
    energy_error = abs(q_hot - q_cold) / max(abs(average_q), 1e-12) * 100.0

    dt1 = data.hot_in - data.cold_out
    dt2 = data.hot_out - data.cold_in
    lmtd = calculate_lmtd(dt1, dt2)
    effective_lmtd = data.correction_factor * lmtd
    effective_u = 1.0 / (1.0 / data.overall_u + data.fouling_resistance)
    required_area = average_q / (effective_u * effective_lmtd)

    tube_area = pi * data.tube_od * data.tube_length
    theoretical_tube_count = required_area / tube_area
    tube_count = int(theoretical_tube_count) + (
        1 if theoretical_tube_count % 1.0 > 1e-12 else 0
    )
    actual_area = tube_count * tube_area

    return {
        "status": "SUCCESS" if energy_error <= 2.0 else "ENERGY_BALANCE_ERROR",
        "heat_hot_W": q_hot,
        "heat_cold_W": q_cold,
        "design_heat_W": average_q,
        "energy_balance_error_percent": energy_error,
        "lmtd_K": lmtd,
        "effective_lmtd_K": effective_lmtd,
        "correction_factor": data.correction_factor,
        "effective_u_W_m2K": effective_u,
        "required_area_m2": required_area,
        "tube_area_m2": tube_area,
        "theoretical_tube_count": theoretical_tube_count,
        "tube_count": tube_count,
        "actual_area_m2": actual_area,
    }


def create_input_from_fluids(
    hot_fluid: str,
    cold_fluid: str,
    hot_in: float,
    hot_out: float,
    cold_in: float,
    cold_out: float,
    hot_mass_flow: float,
    cold_mass_flow: float,
    hot_pressure: float,
    cold_pressure: float,
    overall_u: float,
    correction_factor: float | None = None,
    fouling_resistance: float = 0.0,
    tube_od: float = 0.01905,
    tube_length: float = 5.0,
    tube_passes: int = 2,
) -> dict:
    hot_mean = (hot_in + hot_out) / 2.0
    cold_mean = (cold_in + cold_out) / 2.0

    hot_props = get_fluid_properties(hot_fluid, hot_mean, hot_pressure)
    cold_props = get_fluid_properties(cold_fluid, cold_mean, cold_pressure)

    if correction_factor is None:
        correction_factor = calculate_lmtd_correction_factor(
            hot_in, hot_out, cold_in, cold_out
        )

    exchanger_input = HeatExchangerInput(
        hot_in=hot_in,
        hot_out=hot_out,
        cold_in=cold_in,
        cold_out=cold_out,
        hot_mass_flow=hot_mass_flow,
        cold_mass_flow=cold_mass_flow,
        hot_cp=hot_props.heat_capacity_J_kgK,
        cold_cp=cold_props.heat_capacity_J_kgK,
        overall_u=overall_u,
        correction_factor=correction_factor,
        fouling_resistance=fouling_resistance,
        tube_od=tube_od,
        tube_length=tube_length,
        tube_passes=tube_passes,
    )
    return {
        "input": exchanger_input,
        "hot_properties": hot_props,
        "cold_properties": cold_props,
    }
