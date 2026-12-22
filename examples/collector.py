"""Поиск пути к ближайшей монете или кристаллу в ширину."""
from robot_arena import Decision, Robot, State

# Вставьте значения из лобби между кавычками. Перед публикацией очистите токен.
SERVER_URL = ""  # «Адрес для программы», например http://192.168.1.10:86
TOKEN = ""       # Личный токен игрока без слова Bearer


def decide(robot: State) -> Decision:
    # Наберите robot. или robot.move. для подсказок в IDE.
    if robot.can_pickup and robot.item_here in (robot.ITEMS.COIN, robot.ITEMS.GEM):
        return robot.pickup
    direction = robot.direction_to_nearest(robot.ITEMS.COIN, robot.ITEMS.GEM)
    if direction is not None:
        return robot.move(direction)
    return robot.wait


if __name__ == "__main__":
    Robot(url=SERVER_URL.strip(), key=TOKEN.strip()).run(decide)
