"""Cálculos de error de tipo II (beta)."""

import math
from numbers import Real

from scipy.stats import norm


def calculo_beta(variables: dict, hipotesis: dict) -> float:
    """Calcula beta para un límite crítico unilateral."""

    limite = hipotesis.get("x_critico", variables.get("x_critico"))
    if not isinstance(limite, Real):
        raise ValueError("falta un límite crítico numérico")

    valor_alternativo = hipotesis.get("media_beta")
    if not isinstance(valor_alternativo, (int, float)):
        valor_alternativo = hipotesis.get("desvio_beta")
    if not isinstance(valor_alternativo, (int, float)):
        raise ValueError("falta el valor alternativo")

    error_estandar = variables["desvio"] / math.sqrt(variables["muestra"])
    return float(norm.cdf((limite - valor_alternativo) / error_estandar))


def beta_bilateral(
    limite_inferior: float,
    limite_superior: float,
    valor_alternativo: float,
    desvio: float,
    muestra: int,
) -> float:
    """Calcula la probabilidad de caer dentro de límites bilaterales."""

    if desvio <= 0 or muestra <= 0 or limite_inferior > limite_superior:
        raise ValueError("límites, desvío y muestra no son válidos")
    error_estandar = desvio / math.sqrt(muestra)
    return float(
        norm.cdf((limite_superior - valor_alternativo) / error_estandar)
        - norm.cdf((limite_inferior - valor_alternativo) / error_estandar)
    )
