
def calculate_lmtd_correction_factor(
    hot_in: float,
    hot_out: float,
    cold_in: float,
    cold_out: float,
    shell_passes: int = 1,
) -> float:
    from math import sqrt, log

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

    s = sqrt(r * r + 1)

    denominator = log(
        (2 - p * (r + 1 - s)) /
        (2 - p * (r + 1 + s))
    )

    if abs(r - 1.0) < 1e-7:
        numerator = sqrt(2) * p / (1 - p)
        f = numerator / denominator
    else:
        numerator = log((1 - p) / (1 - p * r))
        f = (s / (r - 1)) * numerator / denominator

    if not 0 < f <= 1:
        raise ValueError("Correction factor outside physical range.")

    return f
