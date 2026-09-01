"""Herramientas para cálculos básicos de estadística aplicada.

Los módulos de este paquete contienen únicamente funciones. Los ejemplos y
las interfaces de línea de comandos viven fuera del paquete para que importar
una función no ejecute entradas interactivas ni imprima resultados.
"""

from .auxiliares import ecuacion_garcia, factor_correccion
from .intervalos import (
    estimacion_desvio,
    estimacion_media,
    intervalo_desvio,
    intervalo_media,
    s_critico,
    x_critico,
)
from .muestras import muestra
from .potencia import beta_bilateral, calculo_beta

__all__ = [
    "beta_bilateral",
    "calculo_beta",
    "ecuacion_garcia",
    "estimacion_desvio",
    "estimacion_media",
    "factor_correccion",
    "intervalo_desvio",
    "intervalo_media",
    "muestra",
    "s_critico",
    "x_critico",
]
