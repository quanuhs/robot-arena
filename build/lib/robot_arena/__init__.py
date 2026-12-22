"""Контур — student client, protocol v1."""
import getpass
import os
import json
import time
import traceback
from urllib.parse import urlsplit
from websockets.sync.client import connect
from websockets.exceptions import ConnectionClosed, InvalidStatus

DIRS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def step(pos, direction):
    dx, dy = DIRS[direction]
    return (pos[0] + dx, pos[1] + dy)


def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class State:
    def __init__(self, data):
        self.raw = data
        self.tick = data["tick"]
        self.match = data["match"]
        self.robots = {b["id"]: b for b in data["robots"]}
        self.id = data["me"]
        self.me = self.robots[self.id]
        self.pos = tuple(self.me["pos"])
        self.grid = data["grid"]
        self.items = {(x, y): v for x, y, v in data["items"]}
        self.timers = {(x, y): t for x, y, t in data["timers"]}
        self.events = data["events"]
        self.actions = {int(i): a for i, a in data.get("actions", {}).items()}
        self.leader = min(self.robots.values(), key=lambda b: (-b.get("score", 0), b["id"]))
        self.messages = data["messages"]

    def tile(self, p):
        x, y = p
        if 0 <= y < len(self.grid) and 0 <= x < len(self.grid[y]):
            return self.grid[y][x]
        return "#"

    def walkable(self, p):
        return self.tile(p)=="." or (self.tile(p) in ("D","H") and p in self.timers)

    def partners(self):
        """Other robots within reach of the same available station."""
        for p in (step(self.pos, d) for d in DIRS):
            if self.tile(p) == "S" and p not in self.timers:
                return sorted(i for i, b in self.robots.items()
                              if i != self.id and distance(p, b["pos"]) == 1)
        return []


class Robot:
    def __init__(self, url=None, key=None):
        url = url or os.getenv("ARENA_URL") or input("Адрес арены: ").strip()
        address = urlsplit(url)
        if (address.scheme not in ("http", "https") or not address.hostname
                or address.username or address.path.strip("/") or address.query or address.fragment):
            raise ValueError("Укажите базовый адрес, например http://localhost:8000")
        scheme = "wss" if address.scheme == "https" else "ws"
        self.url = f"{scheme}://{address.netloc}/api/v1/ws"
        self.key = key or os.getenv("ARENA_KEY") or getpass.getpass("Личный токен: ").strip()

    def run(self, decide):
        last = phase = None
        while True:
            try:
                with connect(self.url, additional_headers={"Authorization": "Bearer " + self.key},
                             open_timeout=5, close_timeout=2) as ws:
                    while True:
                        data = json.loads(ws.recv(timeout=10))
                        status = data["status"], data["active"], data["match"]
                        if phase != status:
                            print(f'Робот №{data["me"]} · {status[0]} · '
                                  f'{"в составе" if status[1] else "ожидание следующего старта"}',
                                  flush=True)
                            phase = status
                        current = data["match"], data["tick"]
                        if (not data["active"] or data["status"] not in ("running", "paused")
                                or data["submitted"] or current == last):
                            continue
                        last = current
                        try:
                            action = decide(State(data)) or {"op": "WAIT"}
                            payload = json.dumps({**action, "match": last[0], "tick": last[1]})
                        except Exception:
                            traceback.print_exc()
                            payload = json.dumps(dict(match=last[0], tick=last[1], op="WAIT"))
                        ws.send(payload)
            except InvalidStatus as e:
                if e.response.status_code in (401, 403):
                    raise SystemExit("Токен отклонён. Войдите в лобби и скопируйте действующий токен.") from None
                print("Соединение отклонено, повтор через 2 секунды")
            except ConnectionClosed as e:
                if e.rcvd and e.rcvd.code == 4001:
                    print("Матч завершён или токен отозван. Откройте страницу лобби.")
                    return
                print("Соединение закрыто, повтор через 2 секунды")
            except OSError:
                print("Связь прервалась, повтор через 2 секунды")
            time.sleep(2)
