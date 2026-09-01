"""Punto de entrada: TUI visible con API HTTP opcionalmente activa."""

import argparse
from threading import Thread

from .server import create_server, run_server


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8000, type=int)
    parser.add_argument(
        "--api-only",
        action="store_true",
        help="Ejecuta solo el servidor HTTP, sin abrir la TUI.",
    )
    parser.add_argument(
        "--tui-only",
        action="store_true",
        help="Abre la TUI sin iniciar el servidor HTTP.",
    )
    args = parser.parse_args()

    if args.api_only and args.tui_only:
        parser.error("--api-only y --tui-only son excluyentes")

    if args.api_only:
        run_server(args.host, args.port)
        return

    from .tui import CapabilityApp

    if args.tui_only:
        CapabilityApp().run()
        return

    server = create_server(args.host, args.port)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        CapabilityApp(f"http://{args.host}:{args.port}").run()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
