"""Ejemplo completo de un intervalo para una media y un desvío."""

import statistics

import numpy as np

from estadistica.auxiliares import ecuacion_garcia
from estadistica.intervalos import intervalo_desvio, intervalo_media


DATOS = [65.1, 65.8, 66.0, 64.9, 65, 66.9, 65.2, 65.2, 65.9, 66.1, 66.2, 65.7]


def ejercicio_1() -> dict[str, tuple[float, float] | float]:
    variables = {
        "media": statistics.mean(DATOS),
        "desvio": float(np.std(DATOS, ddof=1)),
        "muestra": len(DATOS),
        "poblacion": 0,
        "desvio_si": False,
    }
    hipotesis = {"alpha": 0.01, "unilateral": 0}
    return {
        "media": intervalo_media(variables, hipotesis),
        "desvio": intervalo_desvio(variables, hipotesis),
        "muestra_garcia": ecuacion_garcia(0.01, 1, 2.08389),
    }


def main() -> None:
    for nombre, resultado in ejercicio_1().items():
        print(f"{nombre}: {resultado}")


if __name__ == "__main__":
    main()
