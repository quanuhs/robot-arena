"""Локальный полигон для стратегии Python."""
import json
import secrets
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from threading import Lock
from typing import Any, Callable

from robot_arena import State, _action


def _server(decide: Callable[[State], Any]) -> tuple[ThreadingHTTPServer, str]:
    path = "/" + secrets.token_urlsafe(24)
    page = files("robotic").joinpath("practice.html").read_bytes()
    memory: dict[str, Any] = {}
    lock = Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:
            pass

        def allowed(self) -> bool:
            if self.path == path and self.headers.get("Host") == host:
                return True
            self.send_error(404)
            return False

        def reply(self, body: bytes, kind: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.allowed():
                self.reply(page, "text/html")

        def do_POST(self) -> None:
            if not self.allowed():
                return
            if (self.headers.get("Origin") != "http://" + host or
                    self.headers.get_content_type() != "application/json"):
                self.send_error(403)
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 65536:
                    self.send_error(413)
                    return
                state = State(json.loads(self.rfile.read(size)))
                with lock:
                    if state.tick == 0:
                        memory.clear()
                    state.memory = memory
                    action = _action(decide(state))
                    detail = "\n".join(f"{key} = {value!r}" for key, value in memory.items())
                    body = json.dumps(dict(action=action, detail=detail), allow_nan=False)
            except Exception as exc:
                body = json.dumps(dict(error=f"{type(exc).__name__} · {exc}"))
            self.reply(body.encode(), "application/json")

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    host = f"127.0.0.1:{server.server_port}"
    return server, f"http://{host}{path}"


def test(decide: Callable[[State], Any]) -> None:
    """Открывает полигон в браузере на этом компьютере. Ctrl+C завершает тест."""
    server, url = _server(decide)
    with server:
        print(f"Откройте {url} в браузере. Для выхода нажмите Ctrl+C.", flush=True)
        try:
            webbrowser.open(url)
            server.serve_forever()
        except KeyboardInterrupt:
            pass
