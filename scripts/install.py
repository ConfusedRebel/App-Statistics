#!/usr/bin/env python3
"""Instala las dependencias de Estadística Aplicada en un entorno virtual.

Este instalador solo necesita Python y la biblioteca estándar, por lo que
puede ejecutarse en Windows, macOS y Linux:

    python scripts/install.py

El entorno se crea en ``.venv`` por defecto. Se puede iniciar la aplicación
al terminar con:

    python scripts/install.py --run
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"
DEFAULT_VENV_DIR = PROJECT_ROOT / ".venv"
MINIMUM_PYTHON = (3, 10)


def virtualenv_python(venv_dir: Path) -> Path:
    """Devuelve la ruta del intérprete del entorno en cualquier plataforma."""

    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def display_command(command: list[str]) -> str:
    """Formatea un comando para mostrarlo sin depender del shell."""

    return " ".join(f'"{part}"' if " " in part else part for part in command)


def run(command: list[str]) -> None:
    """Ejecuta un comando desde la raíz del proyecto y muestra su progreso."""

    print(f"\n> {display_command(command)}")
    environment = os.environ.copy()
    environment.setdefault("PIP_DISABLE_PIP_VERSION_CHECK", "1")
    subprocess.run(command, cwd=PROJECT_ROOT, env=environment, check=True)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Crea un entorno virtual e instala las dependencias necesarias "
            "para ejecutar la aplicación."
        )
    )
    parser.add_argument(
        "--venv-dir",
        type=Path,
        default=DEFAULT_VENV_DIR,
        help="Directorio del entorno virtual (por defecto: .venv).",
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Inicia la aplicación después de instalar las dependencias.",
    )
    parser.add_argument(
        "app_args",
        nargs=argparse.REMAINDER,
        help="Argumentos opcionales para la aplicación después de --.",
    )
    return parser.parse_args()


def project_path(path: Path) -> Path:
    """Resuelve rutas relativas al proyecto, independientemente del cwd."""

    if path.is_absolute():
        return path
    return PROJECT_ROOT / path


def print_next_steps(venv_dir: Path, python: Path) -> None:
    relative_venv = (
        venv_dir.relative_to(PROJECT_ROOT)
        if venv_dir.is_relative_to(PROJECT_ROOT)
        else venv_dir
    )
    relative_python = (
        python.relative_to(PROJECT_ROOT)
        if python.is_relative_to(PROJECT_ROOT)
        else python
    )
    print("\nDependencias instaladas correctamente.")
    print(f"Python del entorno: {relative_python}")
    print("Para ejecutar la aplicación:")
    if os.name == "nt":
        print(f"  {relative_venv / 'Scripts' / 'Activate.ps1'}")
        print("  python -m api")
    else:
        print(f"  source {relative_venv / 'bin' / 'activate'}")
        print("  python -m api")


def install(venv_dir: Path) -> Path:
    if sys.version_info < MINIMUM_PYTHON:
        minimum = ".".join(map(str, MINIMUM_PYTHON))
        current = ".".join(map(str, sys.version_info[:3]))
        raise RuntimeError(
            f"Python {minimum} o superior es necesario; se encontró Python {current}."
        )

    if not REQUIREMENTS_FILE.is_file():
        raise FileNotFoundError(f"No se encontró {REQUIREMENTS_FILE}.")

    venv_dir.mkdir(parents=True, exist_ok=True)
    python = virtualenv_python(venv_dir)
    if not python.is_file():
        run([sys.executable, "-m", "venv", str(venv_dir)])

    if not python.is_file():
        raise RuntimeError(
            f"No se pudo crear el intérprete del entorno virtual en {python}."
        )

    run([str(python), "-m", "pip", "install", "--upgrade", "pip"])
    run([str(python), "-m", "pip", "install", "-r", str(REQUIREMENTS_FILE)])
    run(
        [
            str(python),
            "-c",
            "import numpy, scipy, textual; from api.tui import CapabilityApp",
        ]
    )
    return python


def main() -> int:
    args = parse_args()
    venv_dir = project_path(args.venv_dir)

    try:
        python = install(venv_dir)
    except (FileNotFoundError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"\nNo se pudieron instalar las dependencias: {error}", file=sys.stderr)
        return 1

    print_next_steps(venv_dir, python)
    if args.run:
        app_args = args.app_args
        if app_args and app_args[0] == "--":
            app_args = app_args[1:]
        completed = subprocess.run(
            [str(python), "-m", "api", *app_args],
            cwd=PROJECT_ROOT,
            check=False,
        )
        return completed.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
