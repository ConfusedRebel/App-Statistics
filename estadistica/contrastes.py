"""Contrastes e intervalos asociados a la varianza."""

from scipy.stats import chi2


def intervalo_varianza(grados_libertad: int, alpha: float) -> tuple[float, float]:
    """Devuelve el intervalo central de chi-cuadrado."""

    if grados_libertad <= 0:
        raise ValueError("grados_libertad debe ser positivo")
    if not 0 < alpha < 1:
        raise ValueError("alpha debe estar entre 0 y 1")
    return tuple(chi2.interval(1 - alpha, df=grados_libertad))
