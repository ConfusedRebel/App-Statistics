"""Servidor HTTP mínimo para el catálogo y el analizador de capacidades."""

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit

from .catalogo import capabilities_for, catalog


class APIHandler(BaseHTTPRequestHandler):
    """Maneja las rutas públicas de la API."""

    server_version = "EstadisticaAplicadaAPI/1.0"

    def _send_json(self, payload: dict[str, Any], status: HTTPStatus) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any] | None:
        try:
            content_length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return None
        if content_length < 0 or content_length > 1_000_000:
            return None
        try:
            payload = json.loads(self.rfile.read(content_length))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        return payload if isinstance(payload, dict) else None

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        path = urlsplit(self.path).path
        if path == "/":
            self._send_json(
                {
                    "name": "Estadística Aplicada API",
                    "endpoints": {
                        "GET /variables": "Lista las entradas y cálculos disponibles.",
                        "POST /capabilities": (
                            "Indica qué cálculos se pueden hacer con los datos enviados."
                        ),
                        "GET /health": "Comprueba que el servidor está activo.",
                    },
                },
                HTTPStatus.OK,
            )
        elif path == "/variables":
            self._send_json(catalog(), HTTPStatus.OK)
        elif path == "/health":
            self._send_json({"status": "ok"}, HTTPStatus.OK)
        else:
            self._send_json({"error": "Ruta no encontrada"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if urlsplit(self.path).path != "/capabilities":
            self._send_json({"error": "Ruta no encontrada"}, HTTPStatus.NOT_FOUND)
            return

        payload = self._read_json()
        if payload is None:
            self._send_json(
                {
                    "error": (
                        "El cuerpo debe ser un objeto JSON válido de menos de 1 MB."
                    )
                },
                HTTPStatus.BAD_REQUEST,
            )
            return

        variables = payload.get("variables", {})
        hipotesis = payload.get("hipotesis", {})
        if not isinstance(variables, dict) or not isinstance(hipotesis, dict):
            self._send_json(
                {"error": "variables e hipotesis deben ser objetos JSON."},
                HTTPStatus.BAD_REQUEST,
            )
            return

        self._send_json(capabilities_for(variables, hipotesis), HTTPStatus.OK)

    def log_message(self, format: str, *args: Any) -> None:
        print(f"[api] {format % args}")


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
) -> ThreadingHTTPServer:
    """Crea el servidor sin iniciarlo; útil para tests o integración."""

    return ThreadingHTTPServer((host, port), APIHandler)


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = create_server(host, port)
    print(f"API disponible en http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nAPI detenida.")
    finally:
        server.server_close()
