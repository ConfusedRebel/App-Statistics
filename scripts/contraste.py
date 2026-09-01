"""CLI para consultar un intervalo de chi-cuadrado."""

from estadistica.contrastes import intervalo_varianza


def main() -> None:
    grados_libertad = int(input("Ingresa los grados de libertad: "))
    alpha = float(input("Ingresa alpha: "))
    print(intervalo_varianza(grados_libertad, alpha))


if __name__ == "__main__":
    main()
