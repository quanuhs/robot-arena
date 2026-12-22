"""Контур — student client, protocol v1."""
from collections import deque
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal
from .commands import (Action as Action, Commands as Commands, Decision as Decision,
                       Direction as Direction, robot as robot)
import getpass
import os
import json
import time
import traceback
from urllib.parse import urlsplit
from websockets.sync.client import connect
from websockets.exceptions import ConnectionClosed, InvalidStatus

Position = tuple[int, int]
Item = Literal["key", "gem", "coin"]


@dataclass(frozen=True)
class Player:
    """Состояние одного участника на начало такта."""
    id: int
    name: str
    pos: Position
    score: float
    holding_key: bool
    distance: int


DIRS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def step(pos: Sequence[int], direction: str) -> Position:
    dx, dy = DIRS[direction]
    return (pos[0] + dx, pos[1] + dy)


def distance(a: Sequence[int], b: Sequence[int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class State(Commands):
    """Снимок карты, датчики и команды для функции decide(robot: State)."""
    def __init__(self, data: dict[str, Any]) -> None:
        self.raw = data
        self.tick: int = data["tick"]
        self.match: str = data["match"]
        self.robots: dict[int, dict[str, Any]] = {b["id"]: b for b in data["robots"]}
        self.id: int = data["me"]
        self.me = self.robots[self.id]
        self.pos: Position = tuple(self.me["pos"])
        self.grid: list[str] = data["grid"]
        self.items: dict[Position, Item] = {(x, y): v for x, y, v in data["items"]}
        self.timers: dict[Position, int] = {(x, y): t for x, y, t in data["timers"]}
        self.events = data["events"]
        self.actions: dict[int, dict[str, Any]] = {int(i): a for i, a in data.get("actions", {}).items()}
        self.leader = min(self.robots.values(), key=lambda b: (-b.get("score", 0), b["id"]))
        self.messages = data["messages"]

        self.score: float = self.me.get("score", 0)
        self.holding_key: bool = self.me.get("item") == "key"
        self.item_here: Item | None = self.items.get(self.pos)
        self.can_pickup: bool = not self.holding_key and self.item_here is not None
        self.players: tuple[Player, ...] = tuple(
            Player(i, b.get("name", ""), (b["pos"][0], b["pos"][1]), b.get("score", 0),
                   b.get("item") == "key", distance(self.pos, b["pos"]))
            for i, b in self.robots.items()
        )
        self._occupied = {player.pos for player in self.players}
        self.station: Position | None = next(
            (q for d in Direction if self.tile(q := step(self.pos, d)) == "S"), None)

    @property
    def station_charge(self) -> int | None:
        """Заряд соседней станции или None, если рядом нет станции."""
        if self.station is None:
            return None
        return self.raw.get("station_capacity", 12) - self.timers.get(self.station, 0)

    @property
    def station_ready(self) -> bool:
        """Готова ли соседняя станция к сделке."""
        return self.station is not None and self.station not in self.timers

    def tile(self, p: Position) -> str:
        """Знак клетки. За краем карты возвращает стену #."""
        x, y = p
        if 0 <= y < len(self.grid) and 0 <= x < len(self.grid[y]):
            return self.grid[y][x]
        return "#"

    def walkable(self, p: Position) -> bool:
        """Проходимость клетки по карте без учёта роботов."""
        return self.tile(p)=="." or (self.tile(p) in ("D","H") and p in self.timers)

    def partners(self) -> list[int]:
        """Номера остальных роботов у той же готовой станции."""
        station = self.station
        if station is None or not self.station_ready:
            return []
        return sorted(i for i, b in self.robots.items()
                      if i != self.id and distance(station, b["pos"]) == 1)

    def can_move(self, direction: Direction) -> bool:
        """Можно ли шагнуть туда по текущему снимку. Конфликты ещё возможны."""
        q = step(self.pos, direction)
        return self.walkable(q) and q not in self._occupied

    @property
    def free_directions(self) -> list[Direction]:
        """Свободные направления с учётом стен, проходов и роботов."""
        return [d for d in Direction if self.can_move(d)]

    def direction_to_nearest(self, *items: Item) -> Direction | None:
        """Первый шаг к ближайшему достижимому предмету. На месте или без пути — None."""
        queue: deque[tuple[Position, Direction | None]] = deque([(self.pos, None)])
        seen = self._occupied.copy()
        while queue:
            p, first = queue.popleft()
            if self.items.get(p) in items:
                return first
            for d in Direction:
                q = step(p, d)
                if q not in seen and self.walkable(q):
                    seen.add(q)
                    queue.append((q, first or d))
        return None


def _action(value: Decision | Mapping[str, Any] | None) -> Mapping[str, Any]:
    if isinstance(value, Direction):
        return robot.move(value)
    return value or robot.wait


class Robot:
    def __init__(self, url: str | None = None, key: str | None = None) -> None:
        url = url or os.getenv("ARENA_URL") or input("Адрес арены: ").strip()
        address = urlsplit(url)
        if (address.scheme not in ("http", "https") or not address.hostname
                or address.username or address.path.strip("/") or address.query or address.fragment):
            raise ValueError("Укажите базовый адрес, например http://localhost:8000")
        scheme = "wss" if address.scheme == "https" else "ws"
        self.url = f"{scheme}://{address.netloc}/api/v1/ws"
        self.key = key or os.getenv("ARENA_KEY") or getpass.getpass("Личный токен: ").strip()

    def run(self, decide: Callable[[State], Decision | Mapping[str, Any] | None]) -> None:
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
                            action = _action(decide(State(data)))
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
