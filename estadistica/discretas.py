"""Funciones para pruebas sencillas sobre una proporción binomial."""

from scipy.stats import binom


def r_critico(n: int, p0: float, alpha: float) -> int | None:
    """Obtiene el menor rechazo crítico para una cola superior."""

    for r in range(n + 1):
        if binom.sf(r - 1, n, p0) <= alpha:
            return r
    return None


def p_sombrerito_critico(r_critico: int, muestras: int) -> float:
    """Calcula la proporción muestral crítica."""

    if muestras <= 0:
        raise ValueError("muestras debe ser positiva")
    return r_critico / muestras


def p_value(exitos: int, muestras: int, probabilidad: float) -> float:
    """Devuelve la probabilidad puntual binomial observada."""

    return float(binom.pmf(exitos, muestras, probabilidad))
