"""Контур. Подключение к арене и запуск стратегии через Robot.declare."""
from collections.abc import Callable, Mapping
from typing import Any

from robot_arena import (
    Action, Board, Commands, Decision, Direction, Event, EventType, Item, Layout,
    Message, Operation, Phase, Player, Position, PreviousAction, RobotInfo, State,
    Tile, distance, robot, step,
)
from robot_arena import Robot as _Client

from .practice import test as test

__all__ = [
    "test",
    "Robot", "State", "Decision", "Strategy", "Action", "Direction", "Item",
    "Layout", "Operation", "Phase", "Player", "Position", "Tile", "Commands",
    "Board", "Event", "EventType", "Message", "PreviousAction", "RobotInfo",
    "distance", "robot", "step",
]

Strategy = Callable[[State], Decision | Mapping[str, Any] | None]


class Robot(_Client, Commands):
    """Робот на арене. Если токен не указан, клиент запросит его в терминале."""

    test = staticmethod(test)

    def __init__(self, url: str | None = None, token: str | None = None, *,
                 key: str | None = None) -> None:
        if token is not None and key is not None:
            raise ValueError("Укажите только один из аргументов token или key")
        super().__init__(url=(url or "").strip(), key=(token or key or "").strip())

    def declare(self, strategy: Strategy | Decision) -> None:
        """Подключиться и играть до конца матча.

        robot.declare(decide) вызывает decide(state) один раз за такт.
        robot.declare(robot.wait) повторяет одно и то же действие каждый такт.
        """
        if callable(strategy):
            self.run(strategy)
        elif isinstance(strategy, (Direction, dict)):
            self.run(lambda state: strategy)
        else:
            raise TypeError("Передайте функцию decide или готовую команду робота")
