"""Resolución del ejercicio de tardanza de los operarios."""

from estadistica.intervalos import intervalo_media
from estadistica.muestras import muestra


DESVIO_POBLACIONAL = 5
ERROR_MAXIMO = 2
ALPHA = 0.01
MEDIA_MUESTRAL = 15


def ejercicio_tardanza() -> dict[str, int | float | tuple[float, float]]:
    """Devuelve el tamaño de muestra y la estimación de la media.

    No se conoce el tamaño del plantel, por lo que se considera una población
    grande y no se aplica corrección por población finita.
    """

    hipotesis = {"alpha": ALPHA}
    muestra_variables = {
        "desvio": DESVIO_POBLACIONAL,
        "desvio_si": True,
        "error": ERROR_MAXIMO,
    }
    tamano_muestra = muestra(muestra_variables, hipotesis)

    media_variables = {
        "media": MEDIA_MUESTRAL,
        "desvio": DESVIO_POBLACIONAL,
        "muestra": tamano_muestra,
        "desvio_si": True,
        "poblacion": 0,
    }
    intervalo = intervalo_media(media_variables, hipotesis)

    return {
        "muestra": tamano_muestra,
        "media_estimada": MEDIA_MUESTRAL,
        "intervalo_media": intervalo,
    }


def main() -> None:
    resultado = ejercicio_tardanza()
    print(f"a) Tamaño de muestra: n = {resultado['muestra']}")
    print(f"b) Media estimada: {resultado['media_estimada']} minutos")
    print(
        "   IC del 99%: "
        f"[{resultado['intervalo_media'][0]:.4f}, "
        f"{resultado['intervalo_media'][1]:.4f}] minutos"
    )


if __name__ == "__main__":
    main()
