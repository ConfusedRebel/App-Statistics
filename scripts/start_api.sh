#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"

if [[ -x "${PROJECT_ROOT}/.venv/bin/python" ]]; then
    PYTHON_BIN="${PROJECT_ROOT}/.venv/bin/python"
elif [[ -x "${PROJECT_ROOT}/venv/bin/python" ]]; then
    PYTHON_BIN="${PROJECT_ROOT}/venv/bin/python"
else
    PYTHON_BIN="${PYTHON_BIN:-python3}"
fi

cd "${PROJECT_ROOT}"

# Keep a terminal opened directly with this launcher visible after the app exits.
# In non-interactive environments (for example CI), finish immediately instead.
set +e
"${PYTHON_BIN}" -m api "$@"
STATUS=$?
set -e

if [[ -t 0 && -t 1 ]]; then
    echo
    read -r -p "Presioná Enter para cerrar esta ventana..." _ || true
fi

exit "${STATUS}"
