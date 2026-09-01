"""Intervalos de confianza para media y desvío estándar.

Las funciones aceptan los diccionarios ``variables`` e ``hipotesis`` que se
usaban en los ejercicios originales. De esta forma los ejemplos siguen
siendo fáciles de leer sin duplicar las fórmulas en varios archivos.
"""

import math
from collections.abc import Sequence

from scipy.stats import chi2, norm, t

from .auxiliares import alpha_para_intervalo, factor_correccion


def _seleccionar_extremo(intervalo: Sequence[float], unilateral: int):
    if unilateral == -1:
        return intervalo[0]
    if unilateral == 1:
        return intervalo[1]
    return tuple(intervalo)


def intervalo_media(variables: dict, hipotesis: dict) -> tuple[float, float]:
    """Calcula el intervalo de confianza bilateral para la media muestral."""

    muestra = variables["muestra"]
    if muestra <= 0:
        raise ValueError("muestra debe ser positiva")

    alpha = alpha_para_intervalo(
        hipotesis["alpha"], hipotesis.get("unilateral", 0)
    )
    if variables["desvio_si"]:
        cuantiles = norm.interval(1 - alpha)
    else:
        cuantiles = t.interval(1 - alpha, df=muestra - 1)

    error = variables["desvio"] / math.sqrt(muestra)
    if variables.get("poblacion", 0) > 0:
        error *= factor_correccion(variables["poblacion"], muestra)

    return tuple(variables["media"] + cuantil * error for cuantil in cuantiles)


def estimacion_media(variables: dict, hipotesis: dict) -> tuple[float, float]:
    """Alias descriptivo de :func:`intervalo_media`."""

    return intervalo_media(variables, hipotesis)


def x_critico(variables: dict, hipotesis: dict):
    """Calcula el intervalo o el límite crítico para la media.

    ``unilateral`` puede valer ``-1`` (límite inferior), ``0`` (bilateral) o
    ``1`` (límite superior). El resultado también se guarda en
    ``hipotesis["x_critico"]`` para mantener la interfaz de los ejercicios.
    """

    unilateral = hipotesis.get("unilateral", 0)
    resultado = _seleccionar_extremo(intervalo_media(variables, hipotesis), unilateral)
    hipotesis["x_critico"] = resultado
    return resultado


def intervalo_desvio(variables: dict, hipotesis: dict) -> tuple[float, float]:
    """Calcula el intervalo de confianza bilateral para el desvío estándar."""

    muestra = variables["muestra"]
    if muestra <= 1:
        raise ValueError("muestra debe ser mayor que 1")

    grados_libertad = muestra - 1
    alpha = alpha_para_intervalo(
        hipotesis["alpha"], hipotesis.get("unilateral", 0)
    )
    chi2_inferior, chi2_superior = chi2.interval(1 - alpha, df=grados_libertad)
    suma_cuadrados = variables["desvio"] ** 2 * grados_libertad

    # Al dividir por los cuantiles de chi-cuadrado se invierte el orden.
    return (
        math.sqrt(suma_cuadrados / chi2_superior),
        math.sqrt(suma_cuadrados / chi2_inferior),
    )


def estimacion_desvio(variables: dict, hipotesis: dict) -> tuple[float, float]:
    """Alias descriptivo de :func:`intervalo_desvio`."""

    return intervalo_desvio(variables, hipotesis)


def s_critico(variables: dict, hipotesis: dict):
    """Calcula el intervalo o el límite crítico para el desvío estándar."""

    unilateral = hipotesis.get("unilateral", 0)
    resultado = _seleccionar_extremo(intervalo_desvio(variables, hipotesis), unilateral)
    hipotesis["s_critico"] = resultado
    return resultado
