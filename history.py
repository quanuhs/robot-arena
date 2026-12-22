"""Доступ к полям протокола через свойства и прежние словарные ключи."""
from typing import Any
from .commands import Direction
from .constants import EventType, Item, Operation


class PreviousAction(dict[str, Any]):
    @property
    def op(self) -> Operation:
        return Operation(self["op"])

    @property
    def direction(self) -> Direction | None:
        return Direction(self["dir"]) if self.get("dir") else None

    @property
    def target(self) -> int | None:
        return self.get("target")

    @property
    def missed(self) -> bool:
        return self.get("missed", False)

    @property
    def text(self) -> str:
        return self.get("text", "")


class Event(dict[str, Any]):
    @property
    def type(self) -> EventType:
        return EventType(self["type"])

    @property
    def actor(self) -> int:
        return self["actor"]

    @property
    def target(self) -> int | None:
        return self.get("target")

    @property
    def item(self) -> Item | None:
        return Item(self["item"]) if self.get("item") else None

    @property
    def station(self) -> tuple[int, int] | None:
        p = self.get("station")
        return (p[0], p[1]) if p else None

    @property
    def participants(self) -> tuple[int, ...]:
        if self.type == EventType.GROUP:
            return tuple(self["participants"])
        if self.target is None:
            return (self.actor,)
        return self.actor, self.target

    @property
    def actions(self) -> tuple[Operation, ...]:
        return tuple(Operation(op) for op in self.get("actions", ()))

    @property
    def points(self) -> tuple[float, ...]:
        return tuple(self.get("points", ()))

    def points_for(self, player_id: int) -> float:
        """Выплата за сделку на станции. Для остальных событий возвращает 0."""
        return dict(zip(self.participants, self.points)).get(player_id, 0)


class Message(dict[str, Any]):
    @property
    def sender(self) -> int:
        return self["sender"]

    @property
    def text(self) -> str:
        return self["text"]


class RobotInfo(dict[str, Any]):
    """Данные робота из снимка, включая счётчики за весь матч."""
    @property
    def id(self) -> int:
        return self["id"]

    @property
    def name(self) -> str:
        return self.get("name", "")

    @property
    def pos(self) -> tuple[int, int]:
        x, y = self["pos"]
        return x, y

    @property
    def score(self) -> float:
        return self.get("score", 0)

    @property
    def item(self) -> Item | None:
        return Item(self["item"]) if self.get("item") else None

    @property
    def holding_key(self) -> bool:
        return self.item == Item.KEY

    @property
    def online(self) -> bool:
        return self.get("online", True)

    @property
    def is_bot(self) -> bool:
        return self.get("ai", False)

    @property
    def cooldown(self) -> int:
        return self.get("cooldown", 0)

    @property
    def helps(self) -> int:
        return self.get("helps", 0)

    @property
    def thefts(self) -> int:
        return self.get("thefts", 0)

    @property
    def missed(self) -> int:
        return self.get("missed", 0)
