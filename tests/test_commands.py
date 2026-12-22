import json
import unittest
from unittest.mock import patch
from robot_arena import Robot, State, robot


def frame():
    return dict(me=1, match='example', tick=0, events=[], messages=[],
                grid=['#####', '#...#', '#.S.#', '#...#', '#####'],
                timers=[], items=[[3,1,'gem']], status='running',
                active=True, submitted=False,
                robots=[dict(id=1,pos=[1,1]),dict(id=2,pos=[2,1],score=7.5)])


class CommandsTest(unittest.TestCase):
    def test_commands(self):
        r = State(frame())
        for op in ('share', 'take', 'wait', 'pickup', 'drop'):
            self.assertEqual(getattr(r, op), dict(op=op.upper()))
        for op in ('give', 'steal', 'climb'):
            self.assertEqual(getattr(r, op)(2), dict(op=op.upper(), target=2))
        self.assertEqual(r.boost(2),dict(op='BOOST',target=2,dir='N'))
        self.assertEqual(r.ladder,dict(op='LADDER',dir='S'))
        self.assertEqual(r.signal(2,'Привет'),dict(op='SIGNAL',target=2,text='Привет'))
        self.assertEqual(r.open(r.move.up),dict(op='OPEN',dir='N'))
        self.assertEqual(r.throw(r.move.west),dict(op='THROW',dir='W'))
        for code, a, b in [('N','north','up'),('S','south','down'),
                           ('W','west','left'),('E','east','right')]:
            for alias in (a,b):
                self.assertEqual(r.move(getattr(r.move,alias)),dict(op='MOVE',dir=code))
        self.assertIsNot(robot.wait,robot.wait)
        with self.assertRaises(ValueError):
            r.signal(2,'x'*65)
        with self.assertRaises(ValueError):
            r.give(41)

    def test_map(self):
        r=State(frame())
        self.assertFalse(r.can_move(r.move.right))
        self.assertEqual(r.free_directions,[r.move.down])
        self.assertEqual(r.direction_to_nearest('gem'),r.move.south)
        self.assertIsNone(r.direction_to_nearest('coin'))
        self.assertEqual(r.players[1].score,7.5)
        data=frame()
        data['items']=[[1,1,'coin']]
        data['robots'][0]['item']='key'
        self.assertFalse(State(data).can_pickup)

    @patch('robot_arena.connect')
    def test_wire(self,connect):
        ws=connect.return_value.__enter__.return_value
        data=frame()
        raw=json.dumps(data)
        ws.recv.side_effect=[raw,raw,json.dumps(dict(data,tick=1)),
                             json.dumps(dict(data,tick=2)),StopIteration()]
        choices=iter([robot.move.left,robot.share,{'op':'WAIT'}])
        with self.assertRaises(StopIteration):
            Robot('http://example.org:86','test').run(lambda r:next(choices))
        self.assertEqual([json.loads(call.args[0]) for call in ws.send.call_args_list],[
            dict(match='example',tick=0,op='MOVE',dir='W'),
            dict(match='example',tick=1,op='SHARE'),
            dict(match='example',tick=2,op='WAIT')])
