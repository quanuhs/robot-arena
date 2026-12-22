"""Поиск пути к ближайшей монете или кристаллу в ширину."""
from collections import deque
from robot_arena import DIRS, Robot, step

# Вставьте значения из лобби между кавычками. Перед публикацией очистите токен.
SERVER_URL = ""  # «Адрес для программы», например http://192.168.1.10:86
TOKEN = ""       # Личный токен игрока без слова Bearer


def decide(w):
    queue = deque([(w.pos, None)])
    seen = {tuple(r["pos"]) for r in w.robots.values()}
    while queue:
        p, first = queue.popleft()
        if w.items.get(p) in ("coin", "gem"):
            return {"op": "MOVE", "dir": first} if first else {"op": "PICKUP"}
        for d in DIRS:
            q = step(p, d)
            if w.walkable(q) and q not in seen:
                seen.add(q)
                queue.append((q, first or d))
    return {"op": "WAIT"}


if __name__ == "__main__":
    Robot(url=SERVER_URL.strip(), key=TOKEN.strip()).run(decide)
