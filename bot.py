"""Стартовый бот. Измените decide и запустите python bot.py."""
from random import choice
import sys
import robotic

# Вставьте значения из лобби между кавычками. Перед публикацией очистите токен.
SERVER_URL = ""  # «Адрес для программы», например http://192.168.1.10:86
TOKEN = ""       # Личный токен игрока без слова Bearer


def decide(robot: robotic.State) -> robotic.Decision:
    # Наберите robot., robot.ITEMS. или robot.move. для подсказок в IDE.
    if robot.can_pickup and robot.item_here in (robot.ITEMS.COIN, robot.ITEMS.GEM, robot.ITEMS.KEY):
        return robot.pickup
    if robot.partners():
        return robot.share
    free = robot.free_directions
    if free:
        return robot.move(choice(free))
    return robot.wait


if __name__ == "__main__":
    if "--test" in sys.argv:
        robotic.test(decide)
        sys.exit()
    robot = robotic.Robot(SERVER_URL, token=TOKEN)
    robot.declare(decide)
