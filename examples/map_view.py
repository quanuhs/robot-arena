"""Read-only local map. Uses the REST API, never sends actions."""
import tkinter as tk
from robot_arena import Board, Item, Tile
import os, getpass, json, threading
from urllib.request import Request, urlopen
from queue import SimpleQueue
from time import sleep

# Вставьте значения из лобби между кавычками. Перед публикацией очистите токен.
SERVER_URL = ""  # «Адрес для программы», например http://192.168.1.10:86
TOKEN = ""       # Личный токен игрока без слова Bearer

url = SERVER_URL.strip() or os.getenv("ARENA_URL") or input("Адрес арены: ").strip()
key = TOKEN.strip() or os.getenv("ARENA_KEY") or getpass.getpass("Токен: ").strip()
req = Request(url.rstrip("/") + "/api/v1/state", headers={"Authorization":"Bearer "+key})
frames = SimpleQueue()


def poll():
    while True:
        try:
            with urlopen(req, timeout=4) as r:
                frames.put(Board(json.load(r)))
        except OSError as e:
            if getattr(e, "code", None) == 401:
                frames.put("Токен недействителен. Откройте страницу арены.")
                return
            frames.put(str(e))
        sleep(0.5)


window = tk.Tk()
canvas = tk.Canvas(window, width=888, height=672, bg="#0f1b28")
canvas.pack()


def render():
    while not frames.empty():
        w = frames.get()
        if isinstance(w, str):
            window.title(w)
            continue
        window.title(f'Робот №{w.id} · {w.status} · такт {w.tick}')
        canvas.delete("all")
        for y, row in enumerate(w.grid):
            for x, cell in enumerate(row):
                color = {Tile.WALL:"#42566b",Tile.DOOR:"#cf963a",Tile.STATION:"#30a285",Tile.LEDGE:"#9d82be"}.get(Tile(cell))
                if (x,y) in w.timers:
                    color = "#33504f"
                if color:
                    canvas.create_rectangle(x*24,y*24,x*24+24,y*24+24,fill=color)
        for (x,y),v in w.items.items():
            canvas.create_text(x*24+12,y*24+12,text={Item.KEY:"K",Item.COIN:"●",Item.GEM:"◆"}[v],fill="gold")
        for b in w.robots.values():
            x,y = b.pos
            canvas.create_oval(x*24,y*24,x*24+24,y*24+24,fill="cyan" if b.id==w.id else "white")
            canvas.create_text(x*24+12,y*24+12,text=b.id)
    window.after(100, render)


threading.Thread(target=poll, daemon=True).start()
render()
window.mainloop()
