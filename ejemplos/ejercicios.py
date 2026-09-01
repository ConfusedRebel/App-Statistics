"""Ejemplo de estimación del desvío estándar."""

from estadistica.intervalos import s_critico


def ejercicio_12() -> float | tuple[float, float]:
    variables = {
        "media": 11.2,
        "desvio": 5,
        "muestra": 10,
        "poblacion": 0,
        "desvio_si": True,
    }
    hipotesis = {
        "unilateral": 1,
        "alpha": 0.05,
        "desvio_alpha": 5,
    }
    return s_critico(variables, hipotesis)


def main() -> None:
    print(f"Ejercicio 12: s crítico = {ejercicio_12()}")


if __name__ == "__main__":
    main()
