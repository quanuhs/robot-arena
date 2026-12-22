"""Команды одного такта. Вызовы создают решение локально."""
from enum import Enum
from typing import Literal, TypedDict


class Direction(str, Enum):
    """Направление на карте. Север сверху."""
    NORTH = "N"
    EAST = "E"
    SOUTH = "S"
    WEST = "W"


class _Fields(TypedDict, total=False):
    dir: str
    target: int
    text: str


class Action(_Fields):
    """Одна команда. Номер матча и такта добавляет Robot.run."""
    op: Literal["WAIT", "MOVE", "PICKUP", "DROP", "THROW", "GIVE", "STEAL",
                "OPEN", "BOOST", "CLIMB", "LADDER", "SHARE", "TAKE", "SIGNAL"]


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
        return {"op": "MOVE", "dir": Direction(direction).value}


class Commands:
    """Команды робота. Верните одну из них из decide."""
    move: Move = Move()

    @property
    def wait(self) -> Action:
        """Остаться на месте и пропустить ход."""
        return {"op": "WAIT"}

    @property
    def pickup(self) -> Action:
        """Подобрать предмет на текущей клетке свободным захватом."""
        return {"op": "PICKUP"}

    @property
    def drop(self) -> Action:
        """Положить ключ на пустой пол под роботом."""
        return {"op": "DROP"}

    @property
    def share(self) -> Action:
        """Выбрать SHARE у соседней станции без указания адресата."""
        return {"op": "SHARE"}

    @property
    def take(self) -> Action:
        """Выбрать TAKE у соседней станции без указания адресата."""
        return {"op": "TAKE"}

    @property
    def ladder(self) -> Action:
        """Спустить лестницу на юг из зала."""
        return {"op": "LADDER", "dir": "S"}

    def throw(self, direction: Direction) -> Action:
        """Бросить ключ на расстояние до трёх клеток."""
        return {"op": "THROW", "dir": Direction(direction).value}

    def open(self, direction: Direction) -> Action:
        """Открыть дверь рядом с роботом."""
        return {"op": "OPEN", "dir": Direction(direction).value}

    def give(self, target: int) -> Action:
        """Передать ключ соседу по его номеру."""
        return {"op": "GIVE", "target": _target(target)}

    def steal(self, target: int) -> Action:
        """Попробовать забрать ключ у соседнего робота."""
        return {"op": "STEAL", "target": _target(target)}

    def boost(self, target: int) -> Action:
        """Подсадить соседа через северный уступ. Ему нужно выбрать climb."""
        return {"op": "BOOST", "target": _target(target), "dir": "N"}

    def climb(self, target: int) -> Action:
        """Взобраться с помощью робота, который выбрал boost."""
        return {"op": "CLIMB", "target": _target(target)}

    def signal(self, target: int, text: str) -> Action:
        """Отправить публичное сообщение длиной 1–64 символа. Занимает такт."""
        if not isinstance(text, str) or not 1 <= len(text) <= 64:
            raise ValueError("Сообщение должно содержать от 1 до 64 символов")
        return {"op": "SIGNAL", "target": _target(target), "text": text}


# Для функций с прежним именем аргумента decide(world).
robot = Commands()
