"""Стартовый бот. Измените decide и запустите python bot.py."""
from random import choice
from robot_arena import Robot, DIRS, step


def decide(world):
    if world.items.get(world.pos) in ("coin", "gem"):
        return {"op": "PICKUP"}
    partners = world.partners()
    if partners:
        return {"op": "SHARE"}
    occupied = {tuple(b["pos"]) for b in world.robots.values()}
    free = [d for d in DIRS if world.walkable(step(world.pos, d))
            and step(world.pos, d) not in occupied]
    return {"op": "MOVE", "dir": choice(free)} if free else {"op": "WAIT"}


if __name__ == "__main__":
    Robot().run(decide)
