"""Ejemplo de una prueba binomial de cola superior."""

from estadistica.discretas import p_sombrerito_critico, p_value, r_critico


def main() -> None:
    muestras = 250
    probabilidad = 0.6
    critico = r_critico(muestras, probabilidad, 0.05)
    print(f"r crítico: {critico}")
    if critico is not None:
        print(f"p sombrerito crítico: {p_sombrerito_critico(critico, muestras)}")
    print(f"probabilidad puntual: {p_value(150, muestras, probabilidad)}")


if __name__ == "__main__":
    main()
