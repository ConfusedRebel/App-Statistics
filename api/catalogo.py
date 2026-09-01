"""Catálogo de entradas y reglas de capacidad de cálculo.

Este módulo no depende del servidor HTTP ni de Textual. La función
capabilities_for se puede reutilizar desde otra interfaz.
"""

from copy import deepcopy
from typing import Any


VARIABLES = [
    {
        "name": "media",
        "group": "variables",
        "type": "number",
        "description": "Media muestral.",
    },
    {
        "name": "desvio",
        "group": "variables",
        "type": "number",
        "description": "Desvío estándar muestral o poblacional conocido.",
    },
    {
        "name": "muestra",
        "group": "variables",
        "type": "integer",
        "description": "Cantidad de observaciones.",
    },
    {
        "name": "poblacion",
        "group": "variables",
        "type": "integer",
        "description": "Tamaño poblacional; 0 representa población infinita.",
    },
    {
        "name": "desvio_si",
        "group": "variables",
        "type": "boolean",
        "description": "Indica si el desvío estándar es conocido.",
    },
    {
        "name": "error",
        "group": "variables",
        "type": "number",
        "description": "Error máximo tolerable.",
    },
    {
        "name": "grados_libertad",
        "group": "variables",
        "type": "integer",
        "description": "Grados de libertad para un intervalo chi-cuadrado.",
    },
    {
        "name": "a",
        "group": "variables",
        "type": "number",
        "description": "Primer parámetro de la ecuación de García.",
    },
    {
        "name": "b",
        "group": "variables",
        "type": "number",
        "description": "Segundo parámetro de la ecuación de García.",
    },
    {
        "name": "razon",
        "group": "variables",
        "type": "number",
        "description": "Relación de varianzas para la ecuación de García.",
    },
    {
        "name": "x_critico",
        "group": "variables",
        "type": "number",
        "description": "Límite crítico de media proporcionado como entrada.",
    },
    {
        "name": "s_critico",
        "group": "variables",
        "type": "number",
        "description": "Límite crítico de desvío proporcionado como entrada.",
    },
]

HIPOTESIS = [
    {
        "name": "alpha",
        "group": "hipotesis",
        "type": "number",
        "description": "Nivel de significación.",
    },
    {
        "name": "beta",
        "group": "hipotesis",
        "type": "number",
        "description": "Probabilidad de error de tipo II.",
    },
    {
        "name": "unilateral",
        "group": "hipotesis",
        "type": "integer",
        "description": "-1 para cola inferior, 0 bilateral y 1 cola superior.",
    },
    {
        "name": "media_alpha",
        "group": "hipotesis",
        "type": "number",
        "description": "Media bajo la hipótesis nula.",
    },
    {
        "name": "media_beta",
        "group": "hipotesis",
        "type": "number",
        "description": "Media bajo la hipótesis alternativa.",
    },
    {
        "name": "desvio_alpha",
        "group": "hipotesis",
        "type": "number",
        "description": "Desvío bajo la hipótesis nula.",
    },
    {
        "name": "desvio_beta",
        "group": "hipotesis",
        "type": "number",
        "description": "Desvío bajo la hipótesis alternativa.",
    },
    {
        "name": "x_critico",
        "group": "hipotesis",
        "type": "number",
        "description": "Límite crítico de media.",
    },
    {
        "name": "s_critico",
        "group": "hipotesis",
        "type": "number",
        "description": "Límite crítico de desvío.",
    },
]


CALCULATIONS = [
    {
        "name": "intervalo_media",
        "description": "Intervalo de confianza para la media.",
        "produces": ["intervalo_media"],
        "requires": {
            "variables": ["media", "desvio", "muestra", "desvio_si"],
            "hipotesis": ["alpha"],
        },
        "optional": {"variables": ["poblacion"]},
    },
    {
        "name": "x_critico",
        "description": "Intervalo o límite crítico para la media.",
        "produces": ["x_critico"],
        "requires": {
            "variables": ["media", "desvio", "muestra", "desvio_si"],
            "hipotesis": ["alpha"],
        },
        "optional": {
            "variables": ["poblacion"],
            "hipotesis": ["unilateral"],
        },
    },
    {
        "name": "intervalo_desvio",
        "description": "Intervalo de confianza para el desvío estándar.",
        "produces": ["intervalo_desvio"],
        "requires": {
            "variables": ["desvio", "muestra"],
            "hipotesis": ["alpha"],
        },
    },
    {
        "name": "s_critico",
        "description": "Intervalo o límite crítico para el desvío estándar.",
        "produces": ["s_critico"],
        "requires": {
            "variables": ["desvio", "muestra"],
            "hipotesis": ["alpha"],
        },
        "optional": {"hipotesis": ["unilateral"]},
    },
    {
        "name": "muestra",
        "description": "Tamaño de muestra para estimar una media.",
        "produces": ["muestra"],
        "requires": {
            "variables": ["desvio", "desvio_si", "error"],
            "hipotesis": ["alpha"],
        },
        "conditional": "beta",
        "optional": {"variables": ["poblacion"]},
    },
    {
        "name": "intervalo_varianza",
        "description": "Intervalo central de chi-cuadrado.",
        "produces": ["intervalo_varianza"],
        "requires": {
            "variables": ["grados_libertad"],
            "hipotesis": ["alpha"],
        },
    },
    {
        "name": "factor_correccion",
        "description": "Factor de corrección por población finita.",
        "produces": ["factor_correccion"],
        "requires": {
            "variables": ["poblacion", "muestra"],
            "hipotesis": [],
        },
    },
    {
        "name": "ecuacion_garcia",
        "description": "Tamaño aproximado de muestra de la ecuación de García.",
        "produces": ["muestra_garcia"],
        "requires": {
            "variables": [],
            "hipotesis": ["alpha"],
        },
        "requires_any": [
            {"variables": ["a", "b"], "hipotesis": []},
            {"variables": ["razon"], "hipotesis": []},
        ],
    },
    {
        "name": "calculo_beta",
        "description": "Error de tipo II para un límite crítico unilateral.",
        "produces": ["beta"],
        "requires": {
            "variables": ["desvio", "muestra"],
            "hipotesis": [],
        },
        "requires_any": [
            {"variables": ["x_critico"], "hipotesis": []},
            {"variables": [], "hipotesis": ["x_critico"]},
        ],
        "requires_value_any": [
            {"variables": [], "hipotesis": ["media_beta"]},
            {"variables": [], "hipotesis": ["desvio_beta"]},
        ],
    },
]


def catalog() -> dict[str, list[dict[str, Any]]]:
    """Devuelve una copia del catálogo público de la API."""

    return {
        "variables": deepcopy(VARIABLES),
        "hipotesis": deepcopy(HIPOTESIS),
        "calculations": deepcopy(CALCULATIONS),
    }


def _present(values: dict[str, Any]) -> set[str]:
    return {key for key, value in values.items() if value is not None}


def _missing(
    requirement: dict[str, list[str]],
    present_variables: set[str],
    present_hipotesis: set[str],
) -> list[str]:
    missing = [
        f"variables.{name}"
        for name in requirement.get("variables", [])
        if name not in present_variables
    ]
    missing.extend(
        f"hipotesis.{name}"
        for name in requirement.get("hipotesis", [])
        if name not in present_hipotesis
    )
    return missing


def _alternatives_missing(
    alternatives: list[dict[str, list[str]]],
    present_variables: set[str],
    present_hipotesis: set[str],
) -> list[str]:
    if any(
        not _missing(option, present_variables, present_hipotesis)
        for option in alternatives
    ):
        return []
    return [
        " o ".join(
            [
                *[f"variables.{name}" for name in option.get("variables", [])],
                *[f"hipotesis.{name}" for name in option.get("hipotesis", [])],
            ]
        )
        for option in alternatives
    ]


def capabilities_for(
    variables: dict[str, Any],
    hipotesis: dict[str, Any],
) -> dict[str, Any]:
    """Indica qué cálculos están disponibles con las entradas recibidas."""

    present_variables = _present(variables)
    present_hipotesis = _present(hipotesis)
    known_variables = {item["name"] for item in VARIABLES}
    known_hipotesis = {item["name"] for item in HIPOTESIS}
    calculations = []

    for specification in CALCULATIONS:
        missing = _missing(
            specification["requires"],
            present_variables,
            present_hipotesis,
        )

        beta = hipotesis.get("beta", 0)
        if (
            specification.get("conditional") == "beta"
            and isinstance(beta, (int, float))
            and beta > 0
        ):
            missing.extend(
                _missing(
                    {"hipotesis": ["media_alpha", "media_beta"]},
                    present_variables,
                    present_hipotesis,
                )
            )

        missing.extend(
            _alternatives_missing(
                specification.get("requires_any", []),
                present_variables,
                present_hipotesis,
            )
        )
        missing.extend(
            _alternatives_missing(
                specification.get("requires_value_any", []),
                present_variables,
                present_hipotesis,
            )
        )
        calculations.append(
            {
                "name": specification["name"],
                "description": specification["description"],
                "produces": specification["produces"],
                "ready": not missing,
                "missing": missing,
            }
        )

    return {
        "provided": {
            "variables": sorted(present_variables),
            "hipotesis": sorted(present_hipotesis),
        },
        "unknown": {
            "variables": sorted(present_variables - known_variables),
            "hipotesis": sorted(present_hipotesis - known_hipotesis),
        },
        "calculable": [
            calculation["name"]
            for calculation in calculations
            if calculation["ready"]
        ],
        "calculations": calculations,
    }
