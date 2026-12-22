"""python -m robotic [bot.py] or python -m robotic --docs"""
import argparse
from pathlib import Path
import runpy
import sys
import webbrowser

from . import State, Decision, test


def demo(robot: State) -> Decision:
    robot.memory["steps"] = robot.tick + 1
    if robot.can_pickup and robot.item_here in (robot.ITEMS.COIN, robot.ITEMS.GEM):
        return robot.pickup
    if robot.partners():
        return robot.share
    direction = robot.direction_to_nearest(robot.ITEMS.COIN)
    return robot.move(direction) if direction else robot.wait


def main() -> None:
    parser = argparse.ArgumentParser(description="Контур · локальный полигон")
    parser.add_argument("file", nargs="?", type=Path, help="Свой файл с функцией decide(robot)")
    parser.add_argument("--docs", action="store_true", help="Открыть справочник Python")
    args = parser.parse_args()
    if args.docs:
        url = Path(__file__).with_name("guide.html").resolve().as_uri()
        print(url, flush=True)
        webbrowser.open(url)
        return
    strategy = demo
    if args.file:
        path = args.file.resolve()
        if path.suffix.lower() != ".py" or not path.is_file():
            parser.error("Укажите существующий файл .py")
        sys.path.insert(0, str(path.parent))
        strategy = runpy.run_path(str(path), run_name="__practice__").get("decide")
        if not callable(strategy):
            parser.error("Не найдена функция decide(robot)")
    test(strategy)


if __name__ == "__main__":
    main()
