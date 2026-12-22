import unittest
from robot_arena import State
from examples.collector import decide
from bot import decide as starter


def sample(events=None, match="A"):
    return State(dict(me=2, match=match, tick=1, events=events or [], messages=[],
                      grid=["#####", "#.S.#", "#...#", "#####"], timers=[],
                      items=[[1, 2, "coin"]], robots=[dict(id=2, pos=[1, 1]),
                                                     dict(id=3, pos=[3, 1])]))


class BotTests(unittest.TestCase):
    def test_route(self):
        self.assertEqual(decide(sample()), {"op": "MOVE", "dir": "S"})

    def test_start(self):
        self.assertEqual(starter(sample()), {"op": "SHARE"})

    def test_busy_station(self):
        world = sample()
        world.timers[(2, 1)] = 5
        self.assertEqual(world.partners(), [])
        self.assertFalse(world.walkable((2,1)))
        self.assertFalse(sample().walkable((2,1)))

    def test_history(self):
        data=sample().raw
        data['actions']={'3':{'op':'WAIT','missed':True}}
        data['robots'][1]['score']=40
        w=State(data)
        self.assertEqual(w.leader['id'],3)
        self.assertTrue(w.actions[3]['missed'])
