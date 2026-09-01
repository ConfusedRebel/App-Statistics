"""Funciones auxiliares compartidas por los cálculos estadísticos."""

import math

from scipy.stats import norm


def alpha_para_intervalo(alpha: float, unilateral: int = 0) -> float:
    """Devuelve el alpha que necesita una distribución bilateral.

    Los intervalos de SciPy reciben la probabilidad central del intervalo.
    Para obtener un límite unilateral y elegir uno de sus extremos se usa el
    intervalo bilateral equivalente, que duplica ``alpha``.
    """

    if not 0 < alpha < 1:
        raise ValueError("alpha debe estar entre 0 y 1")
    if unilateral not in (-1, 0, 1):
        raise ValueError("unilateral debe ser -1, 0 o 1")
    return 2 * alpha if unilateral else alpha


def factor_correccion(poblacion: int, muestra: int) -> float:
    """Factor de corrección por población finita."""

    if poblacion <= 0:
        raise ValueError("poblacion debe ser positiva")
    if muestra < 0 or muestra > poblacion:
        raise ValueError("muestra debe estar entre 0 y poblacion")
    return math.sqrt((poblacion - muestra) / poblacion)


def ecuacion_garcia(
    alpha: float,
    a: float,
    b: float,
    razon: float | None = None,
) -> float:
    """Calcula el tamaño aproximado de muestra de la ecuación de García.

    ``razon`` permite pasar directamente la relación de varianzas. Si no se
    proporciona, se calcula como ``b / a``.
    """

    if razon is None:
        if a == 0:
            raise ValueError("a no puede ser cero si no se indica razon")
        razon = b / a
    if razon <= 0 or razon == 1:
        raise ValueError("razon debe ser positiva y distinta de 1")

    raiz_tres = math.cbrt(razon)
    z = norm.ppf(1 - alpha / 2)
    coeficiente = z * (raiz_tres + 1) / (2 * (raiz_tres - 1))
    grados_libertad = (2 / 9) * (coeficiente + math.sqrt(coeficiente**2 + 1)) ** 3
    return grados_libertad + 1
