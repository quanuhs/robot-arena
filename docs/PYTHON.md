# Команды робота для Python

В [bot.py](../bot.py) оставьте сигнатуру `def decide(robot: State) -> Decision:`. На каждом такте функция получает свежий снимок. Верните одну команду. Выполняется только та команда, которую вы вернули.

## Все 14 действий

| Строка в decide | Что запросит робот |
| --- | --- |
| `return robot.wait` | Подождать |
| `return robot.move(robot.move.left)` | Шагнуть влево |
| `return robot.pickup` | Поднять предмет под собой |
| `return robot.drop` | Положить ключ на пустой пол |
| `return robot.throw(robot.move.right)` | Бросить ключ вправо |
| `return robot.give(2)` | Передать ключ соседу №2 |
| `return robot.steal(2)` | Забрать ключ у соседа №2 |
| `return robot.open(robot.move.north)` | Открыть дверь сверху |
| `return robot.boost(2)` | Подсадить №2 через северный уступ |
| `return robot.climb(1)` | Взобраться с помощью №1 |
| `return robot.ladder` | Спустить лестницу на юг |
| `return robot.share` | Выбрать SHARE у станции |
| `return robot.take` | Выбрать TAKE у станции |
| `return robot.signal(2, "К двери")` | Отправить №2 публичное сообщение до 64 символов |

Направления попарно равнозначны. Вверх — `up` и `north`, вправо — `right` и `east`, вниз — `down` и `south`, влево — `left` и `west`. Для обычного шага работают обе формы, `return robot.move(robot.move.left)` и `return robot.move.left`.

## Что можно проверить до хода

| Выражение | Результат |
| --- | --- |
| `robot.id`, `robot.pos`, `robot.score`, `robot.tick` | Номер, координаты, очки, такт |
| `robot.can_pickup` | Под роботом есть предмет и захват пуст |
| `robot.item_here` | Строка coin, gem, key или значение None |
| `robot.holding_key` | Робот несёт ключ |
| `robot.can_move(robot.move.up)` | Сверху можно пройти и клетка свободна на начало такта |
| `robot.free_directions` | Список доступных направлений |
| `robot.direction_to_nearest("coin", "gem")` | Первый шаг по кратчайшему доступному пути или None, если предмет уже под роботом либо пути нет |
| `robot.station_ready`, `robot.station_charge` | Готовность и заряд соседней станции. Вдали от станции заряд равен None |
| `robot.partners()` | Номера других роботов у той же готовой станции |
| `robot.players` | Все роботы, включая своего. У каждого есть id, name, pos, score, holding_key, distance |
| `robot.actions`, `robot.events`, `robot.messages` | Предыдущие решения, события и входящие сообщения |

Пример обхода соседей с подсказками IDE. Расстояние считается по горизонтали и вертикали без учёта стен.

```python
from robot_arena import Decision, State

def decide(robot: State) -> Decision:
    for player in robot.players:
        if player.distance == 1 and player.holding_key:
            return robot.signal(player.id, "Откроешь дверь?")
    return robot.wait
```

Если ваша функция уже называется `decide(world: State)`, можно оставить имя `world` и писать `return world.share`. Другой вариант — `from robot_arena import robot` для команд и `world` для доступа к состоянию. Старые словари действий также поддерживаются.
