# Команды робота для Python

В [bot.py](../bot.py) оставьте сигнатуру `def decide(robot: robotic.State) -> robotic.Decision:`. На каждом такте функция получает свежий снимок. Верните одну команду. Выполняется только та команда, которую вы вернули.

## Имена для автодополнения

Наберите `robot.ITEMS.` и выберите объект. Имена доступны через аргумент `robot: robotic.State` в функции `decide`. Для сравнения используйте `==`.

| Группа | Доступные имена |
| --- | --- |
| `robot.ITEMS` | COIN, GEM, KEY, STATION, DOOR, LEDGE, WALL, FLOOR, ROBOT |
| `robot.TILES` | FLOOR, WALL, STATION, DOOR, LEDGE |
| `robot.DIRECTIONS` | NORTH, EAST, SOUTH, WEST |
| `robot.ACTIONS` | WAIT, MOVE, PICKUP, DROP, THROW, GIVE, STEAL, OPEN, BOOST, CLIMB, LADDER, SHARE, TAKE, SIGNAL |
| `robot.EVENTS` | OPEN, LADDER, GIVE, STEAL, BOOST, THROW, PICKUP, DROP, PAIR, GROUP |
| `robot.PHASES` | LOBBY, RUNNING, PAUSED, FINISHED |
| `robot.LAYOUTS` | STANDARD, MAZE |

```python
import robotic

def decide(robot: robotic.State) -> robotic.Decision:
    if robot.can_pickup and robot.item_here in (robot.ITEMS.COIN, robot.ITEMS.GEM):
        return robot.pickup
    if robot.look(robot.move.up) == robot.ITEMS.DOOR and robot.holding_key:
        return robot.open(robot.move.up)
    direction = robot.direction_to_nearest(robot.ITEMS.KEY, robot.ITEMS.COIN)
    if direction is not None:
        return robot.move(direction)
    return robot.wait
```

Команда `return robot.share` отправляет решение. Константа `robot.ACTIONS.SHARE` нужна для проверки уже принятого решения.

```python
previous = robot.actions.get(robot.leader.id)
if previous and previous.op == robot.ACTIONS.SHARE:
    print(robot.leader.name, robot.leader.score)

for event in robot.events:
    if event.type in (robot.EVENTS.PAIR, robot.EVENTS.GROUP):
        print(event.station, event.points_for(robot.id))
```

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
| `robot.item_here` | Предмет на полу под роботом. Значения из robot.ITEMS или None |
| `robot.holding_key` | Робот несёт ключ |
| `robot.can_move(robot.move.up)` | Сверху можно пройти и клетка свободна на начало такта |
| `robot.free_directions` | Список доступных направлений |
| `robot.direction_to_nearest(robot.ITEMS.COIN, robot.ITEMS.GEM)` | Первый шаг по кратчайшему доступному пути или None, если предмет уже под роботом либо пути нет |
| `robot.direction_to_nearest(robot.ITEMS.STATION)` | Первый шаг до подхода к станции. Если вы рядом или пути нет, возвращается None. Готовность станции проверяйте отдельно |
| `robot.item_at(robot.pos)` | Предмет или объект карты. Для пустого пола None |
| `robot.tile(robot.pos)` | Тип клетки из robot.TILES без учёта предметов и роботов |
| `robot.look(robot.move.left)` | Слева виден робот, предмет или объект из robot.ITEMS. Для пустого пола None |
| `robot.player_at(robot.pos)` | Участник на клетке или None |
| `robot.status`, `robot.layout` | Текущая фаза и тип карты |
| `robot.station_ready`, `robot.station_charge` | Готовность и заряд соседней станции. Вдали от станции заряд равен None |
| `robot.partners()` | Номера других роботов у той же готовой станции |
| `robot.players` | Все роботы, включая своего. У каждого есть id, name, pos, score, holding_key, distance, last_action, cooldown, is_bot, online |
| `robot.robots[2].score`, `robot.leader.id` | Очки робота №2 и номер лидера |
| `robot.actions.get(2)` | Предыдущее решение №2 или None. Доступны op, direction, target, missed, text |
| `robot.events` | События с полями type, actor, target, item, station, participants, actions, points |
| `robot.messages` | Входящие сообщения с полями sender и text |

Пример обхода соседей с подсказками IDE. Расстояние считается по горизонтали и вертикали без учёта стен.

```python
import robotic

def decide(robot: robotic.State) -> robotic.Decision:
    for player in robot.players:
        if player.distance == 1 and player.holding_key:
            return robot.signal(player.id, "Откроешь дверь?")
    return robot.wait
```

Если ваша функция уже называется `decide(world: robotic.State)`, можно оставить имя `world` и писать `return world.share`. Другой вариант — `from robotic import robot` для команд и `world` для доступа к состоянию. Старые словари действий также поддерживаются.
