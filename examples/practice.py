"""python examples/practice.py — запустите после установки пакета."""
import robotic


def decide(robot: robotic.State) -> robotic.Decision:
    memory = robot.memory
    memory["visits"] = memory.get("visits", 0) + 1
    if robot.can_pickup and robot.item_here in (robot.ITEMS.COIN, robot.ITEMS.GEM):
        return robot.pickup
    if robot.move.east in robot.free_directions:
        return robot.move.east
    return robot.wait


if __name__ == "__main__":
    robotic.test(decide)
