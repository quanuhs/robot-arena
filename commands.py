"""Команды одного такта. Вызовы создают решение локально."""
from enum import Enum
from typing import TypedDict
from .constants import (ItemNames, TileNames, Operation, OperationNames,
                        EventTypeNames, PhaseNames, LayoutNames)


class Direction(str, Enum):
    """Направление на карте. Север сверху."""
    NORTH = "N"
    EAST = "E"
    SOUTH = "S"
    WEST = "W"


class DirectionNames:
    NORTH = Direction.NORTH
    EAST = Direction.EAST
    SOUTH = Direction.SOUTH
    WEST = Direction.WEST


class _Fields(TypedDict, total=False):
    dir: str
    target: int
    text: str


class Action(_Fields):
    """Одна команда. Номер матча и такта добавляет Robot.run."""
    op: Operation


Decision = Action | Direction


def _target(number: int) -> int:
    if type(number) is not int or not 1 <= number <= 40:
        raise ValueError("Номер робота должен быть целым числом от 1 до 40")
    return number


class Move:
    """Шаг на одну клетку. Например, robot.move(robot.move.left)."""
    north = Direction.NORTH
    up = Direction.NORTH
    east = Direction.EAST
    right = Direction.EAST
    south = Direction.SOUTH
    down = Direction.SOUTH
    west = Direction.WEST
    left = Direction.WEST

    def __call__(self, direction: Direction) -> Action:
        """Сделать шаг в указанном направлении."""
        return {"op": Operation.MOVE, "dir": Direction(direction).value}


class Commands:
    """Команды робота. Верните одну из них из decide."""
    ITEMS = ItemNames()
    TILES = TileNames()
    ACTIONS = OperationNames()
    EVENTS = EventTypeNames()
    PHASES = PhaseNames()
    LAYOUTS = LayoutNames()
    DIRECTIONS = DirectionNames()
    move: Move = Move()

    @property
    def wait(self) -> Action:
        """Остаться на месте и пропустить ход."""
        return {"op": Operation.WAIT}

    @property
    def pickup(self) -> Action:
        """Подобрать предмет на текущей клетке свободным захватом."""
        return {"op": Operation.PICKUP}

    @property
    def drop(self) -> Action:
        """Положить ключ на пустой пол под роботом."""
        return {"op": Operation.DROP}

    @property
    def share(self) -> Action:
        """Выбрать SHARE у соседней станции без указания адресата."""
        return {"op": Operation.SHARE}

    @property
    def take(self) -> Action:
        """Выбрать TAKE у соседней станции без указания адресата."""
        return {"op": Operation.TAKE}

    @property
    def ladder(self) -> Action:
        """Спустить лестницу на юг из зала."""
        return {"op": Operation.LADDER, "dir": Direction.SOUTH.value}

    def throw(self, direction: Direction) -> Action:
        """Бросить ключ на расстояние до трёх клеток."""
        return {"op": Operation.THROW, "dir": Direction(direction).value}

    def open(self, direction: Direction) -> Action:
        """Открыть дверь рядом с роботом."""
        return {"op": Operation.OPEN, "dir": Direction(direction).value}

    def give(self, target: int) -> Action:
        """Передать ключ соседу по его номеру."""
        return {"op": Operation.GIVE, "target": _target(target)}

    def steal(self, target: int) -> Action:
        """Попробовать забрать ключ у соседнего робота."""
        return {"op": Operation.STEAL, "target": _target(target)}

    def boost(self, target: int) -> Action:
        """Подсадить соседа через северный уступ. Ему нужно выбрать climb."""
        return {"op": Operation.BOOST, "target": _target(target), "dir": Direction.NORTH.value}

    def climb(self, target: int) -> Action:
        """Взобраться с помощью робота, который выбрал boost."""
        return {"op": Operation.CLIMB, "target": _target(target)}

    def signal(self, target: int, text: str) -> Action:
        """Отправить публичное сообщение длиной 1–64 символа. Занимает такт."""
        if not isinstance(text, str) or not 1 <= len(text) <= 64:
            raise ValueError("Сообщение должно содержать от 1 до 64 символов")
        return {"op": Operation.SIGNAL, "target": _target(target), "text": text}


# Для функций с прежним именем аргумента decide(world).
robot = Commands()
