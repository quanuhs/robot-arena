"""Контур — student client, protocol v1."""
from collections import deque
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any
from .constants import (Item as Item, Tile as Tile, Operation as Operation,
                        EventType as EventType, Phase as Phase, Layout as Layout)
from .history import Event as Event, PreviousAction as PreviousAction, Message as Message, RobotInfo as RobotInfo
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



@dataclass(frozen=True)
class Player:
    """Состояние одного участника на начало такта."""
    id: int
    name: str
    pos: Position
    score: float
    holding_key: bool
    distance: int
    last_action: PreviousAction | None = None
    cooldown: int = 0
    is_bot: bool = False
    online: bool = True


DIRS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


def step(pos: Sequence[int], direction: str) -> Position:
    dx, dy = DIRS[direction]
    return (pos[0] + dx, pos[1] + dy)


def distance(a: Sequence[int], b: Sequence[int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Board(Commands):
    """Карта для просмотра в лобби и во время матча."""
    def __init__(self, data: dict[str, Any]) -> None:
        self.raw = data
        self.status: Phase = Phase(data.get("status", Phase.RUNNING))
        self.layout: Layout = Layout(data.get("layout", Layout.STANDARD))
        self.tick: int = data["tick"]
        self.match: str = data["match"]
        self.id: int = data["me"]
        self.robots: dict[int, RobotInfo] = {b["id"]: RobotInfo(b) for b in data["robots"]}
        self.grid: list[str] = data["grid"]
        self.items: dict[Position, Item] = {(x, y): Item(v) for x, y, v in data["items"]}
        self.timers: dict[Position, int] = {(x, y): t for x, y, t in data["timers"]}


class State(Board):
    """Снимок карты, датчики и команды для функции decide(robot: State)."""
    def __init__(self, data: dict[str, Any]) -> None:
        super().__init__(data)
        self.memory: dict[str, Any] = {}
        self.me: RobotInfo = self.robots[self.id]
        self.pos: Position = self.me.pos
        self.events: list[Event] = [Event(e) for e in data["events"]]
        self.actions: dict[int, PreviousAction] = {int(i): PreviousAction(a) for i, a in data.get("actions", {}).items()}
        self.leader: RobotInfo = min(self.robots.values(), key=lambda b: (-b.score, b.id))
        self.messages: list[Message] = [Message(m) for m in data["messages"]]

        self.score: float = self.me.score
        self.holding_key: bool = self.me.holding_key
        self.item_here: Item | None = self.items.get(self.pos)
        self.can_pickup: bool = not self.holding_key and self.item_here is not None
        self.players: tuple[Player, ...] = tuple(
            Player(i, b.name, b.pos, b.score, b.holding_key, distance(self.pos, b.pos),
                   self.actions.get(i), b.cooldown, b.is_bot, b.online)
            for i, b in self.robots.items()
        )
        self._occupied = {player.pos for player in self.players}
        self.station: Position | None = next(
            (q for d in Direction if self.tile(q := step(self.pos, d)) == Tile.STATION), None)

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

    def tile(self, p: Position) -> Tile:
        """Знак клетки. За краем карты возвращает стену #."""
        x, y = p
        if 0 <= y < len(self.grid) and 0 <= x < len(self.grid[y]):
            return Tile(self.grid[y][x])
        return Tile.WALL

    def item_at(self, p: Position) -> Item | None:
        """Предмет или объект карты. Для пустого пола возвращает None."""
        if p in self.items:
            return self.items[p]
        tile = self.tile(p)
        return None if tile == Tile.FLOOR else Item(tile.value)

    def look(self, direction: Direction) -> Item | None:
        """Соседняя клетка. Сначала виден робот, затем предмет или объект."""
        p = step(self.pos, direction)
        return Item.ROBOT if p in self._occupied else self.item_at(p)

    def player_at(self, p: Position) -> Player | None:
        """Робот на клетке или None."""
        return next((player for player in self.players if player.pos == p), None)

    def walkable(self, p: Position) -> bool:
        """Проходимость клетки по карте без учёта роботов."""
        tile = self.tile(p)
        return tile == Tile.FLOOR or (tile in (Tile.DOOR, Tile.LEDGE) and p in self.timers)

    def partners(self) -> list[int]:
        """Номера остальных роботов у той же готовой станции."""
        station = self.station
        if station is None or not self.station_ready:
            return []
        return sorted(i for i, b in self.robots.items()
                      if i != self.id and distance(station, b.pos) == 1)

    def can_move(self, direction: Direction) -> bool:
        """Можно ли шагнуть туда по текущему снимку. Конфликты ещё возможны."""
        q = step(self.pos, direction)
        return self.walkable(q) and q not in self._occupied

    @property
    def free_directions(self) -> list[Direction]:
        """Свободные направления с учётом стен, проходов и роботов."""
        return [d for d in Direction if self.can_move(d)]

    def direction_to_nearest(self, *items: Item) -> Direction | None:
        """Шаг к предмету или подходу к объекту. На месте или без пути — None."""
        if not items:
            return None
        goals = {Item(item) for item in items}
        adjacent = goals.intersection({Item.STATION, Item.DOOR, Item.LEDGE, Item.WALL, Item.ROBOT})
        queue: deque[tuple[Position, Direction | None]] = deque([(self.pos, None)])
        seen = self._occupied.copy()
        while queue:
            p, first = queue.popleft()
            if self.items.get(p) in goals or (Item.FLOOR in goals and self.tile(p) == Tile.FLOOR):
                return first
            if adjacent:
                for d in Direction:
                    neighbor = step(p, d)
                    if Item.ROBOT in adjacent and neighbor in self._occupied and neighbor != self.pos:
                        return first
                    if self.tile(neighbor) in adjacent:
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
        memory: dict[str, Any] = {}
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
                        if (not data["active"] or data["status"] not in (Phase.RUNNING, Phase.PAUSED)
                                or data["submitted"] or current == last):
                            continue
                        if last is None or last[0] != current[0]:
                            memory.clear()
                        last = current
                        try:
                            state = State(data)
                            state.memory = memory
                            action = _action(decide(state))
                            payload = json.dumps({**action, "match": last[0], "tick": last[1]})
                        except Exception:
                            traceback.print_exc()
                            payload = json.dumps(dict(match=last[0], tick=last[1], op=Operation.WAIT))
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
