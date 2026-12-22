"""Имена объектов и состояний. Значения совпадают с протоколом арены."""
from enum import Enum


class _Code(str, Enum):
    def __str__(self) -> str:
        return self.value


class Item(_Code):
    """Предметы и объекты карты для поиска и проверки клеток."""
    COIN = "coin"
    GEM = "gem"
    KEY = "key"
    STATION = "S"
    DOOR = "D"
    LEDGE = "H"
    WALL = "#"
    FLOOR = "."
    ROBOT = "robot"


class Tile(_Code):
    """Геометрия карты, независимо от роботов и предметов на полу."""
    FLOOR = "."
    WALL = "#"
    DOOR = "D"
    LEDGE = "H"
    STATION = "S"


class Operation(_Code):
    WAIT = "WAIT"
    MOVE = "MOVE"
    PICKUP = "PICKUP"
    DROP = "DROP"
    THROW = "THROW"
    GIVE = "GIVE"
    STEAL = "STEAL"
    OPEN = "OPEN"
    BOOST = "BOOST"
    CLIMB = "CLIMB"
    LADDER = "LADDER"
    SHARE = "SHARE"
    TAKE = "TAKE"
    SIGNAL = "SIGNAL"


class EventType(_Code):
    OPEN = "OPEN"
    LADDER = "LADDER"
    GIVE = "GIVE"
    STEAL = "STEAL"
    BOOST = "BOOST"
    THROW = "THROW"
    PICKUP = "PICKUP"
    DROP = "DROP"
    PAIR = "PAIR"
    GROUP = "GROUP"


class Phase(_Code):
    LOBBY = "lobby"
    RUNNING = "running"
    PAUSED = "paused"
    FINISHED = "finished"


class Layout(_Code):
    STANDARD = "standard"
    MAZE = "maze"


class ItemNames:
    COIN = Item.COIN
    GEM = Item.GEM
    KEY = Item.KEY
    STATION = Item.STATION
    DOOR = Item.DOOR
    LEDGE = Item.LEDGE
    WALL = Item.WALL
    FLOOR = Item.FLOOR
    ROBOT = Item.ROBOT


class TileNames:
    FLOOR = Tile.FLOOR
    WALL = Tile.WALL
    DOOR = Tile.DOOR
    LEDGE = Tile.LEDGE
    STATION = Tile.STATION


class OperationNames:
    WAIT = Operation.WAIT
    MOVE = Operation.MOVE
    PICKUP = Operation.PICKUP
    DROP = Operation.DROP
    THROW = Operation.THROW
    GIVE = Operation.GIVE
    STEAL = Operation.STEAL
    OPEN = Operation.OPEN
    BOOST = Operation.BOOST
    CLIMB = Operation.CLIMB
    LADDER = Operation.LADDER
    SHARE = Operation.SHARE
    TAKE = Operation.TAKE
    SIGNAL = Operation.SIGNAL


class EventTypeNames:
    OPEN = EventType.OPEN
    LADDER = EventType.LADDER
    GIVE = EventType.GIVE
    STEAL = EventType.STEAL
    BOOST = EventType.BOOST
    THROW = EventType.THROW
    PICKUP = EventType.PICKUP
    DROP = EventType.DROP
    PAIR = EventType.PAIR
    GROUP = EventType.GROUP


class PhaseNames:
    LOBBY = Phase.LOBBY
    RUNNING = Phase.RUNNING
    PAUSED = Phase.PAUSED
    FINISHED = Phase.FINISHED


class LayoutNames:
    STANDARD = Layout.STANDARD
    MAZE = Layout.MAZE
