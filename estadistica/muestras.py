"""Cálculo del tamaño de muestra."""

import math

from scipy.stats import norm, t

from .auxiliares import factor_correccion


def _cuantil_superior(alpha: float) -> float:
    if not 0 < alpha < 1:
        raise ValueError("alpha debe estar entre 0 y 1")
    return norm.ppf(1 - alpha / 2)


def muestra(variables: dict, hipotesis: dict) -> int:
    """Calcula el tamaño de muestra para estimar una media.

    ``variables`` debe incluir ``desvio``, ``desvio_si`` y ``error``;
    ``hipotesis`` debe incluir ``alpha``. Si también se conoce ``beta`` y la
    diferencia entre medias, se usa la fórmula con potencia.
    """

    alpha = hipotesis["alpha"]
    desvio = variables["desvio"]
    error = variables.get("error")
    if desvio <= 0 or error is None or error <= 0:
        raise ValueError("desvio y error deben ser positivos")

    beta = hipotesis.get("beta", 0)
    if beta > 0:
        media_alpha = hipotesis.get("media_alpha")
        media_beta = hipotesis.get("media_beta")
        if media_alpha is None or media_beta is None or media_alpha == media_beta:
            raise ValueError("se necesitan media_alpha y media_beta distintas")
        z_alpha = _cuantil_superior(alpha)
        z_beta = norm.ppf(1 - beta)
        diferencia = abs(media_beta - media_alpha)
        n = ((z_alpha + z_beta) * desvio / diferencia) ** 2
    elif variables["desvio_si"]:
        n = (_cuantil_superior(alpha) * desvio / error) ** 2
    else:
        # Aproximación iterativa: el valor crítico t depende de n.
        grados_libertad = 100
        while True:
            siguiente = math.ceil(
                (t.ppf(1 - alpha / 2, df=grados_libertad) * desvio / error) ** 2
            )
            if siguiente == grados_libertad + 1:
                n = siguiente
                break
            grados_libertad = max(1, siguiente - 1)

    n = math.ceil(n)
    poblacion = variables.get("poblacion", 0)
    if poblacion > 0:
        if n > poblacion:
            n = poblacion
        n = math.ceil(poblacion * n / (poblacion + n - 1))
    return n
