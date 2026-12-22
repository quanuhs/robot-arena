import unittest
from robot_arena import State, Board, Item, Tile, Operation, Phase, EventType, Layout, robot


def state():
    return State(dict(me=1,match='M',tick=1,status='paused',layout='maze',
        grid=['#######','#...S.#','#.....#','#######'],
        robots=[dict(id=1,pos=[1,1]),dict(id=2,pos=[2,2],score=22.5,item='key')],
        items=[[1,1,'gem'],[3,2,'coin']],timers=[],
        actions={'2':dict(op='MOVE',dir='E')},messages=[dict(sender=2,text='Hi')],
        events=[dict(type='GROUP',actor=2,participants=[1,2,3,4],station=[4,1],
                     actions=['SHARE','TAKE','SHARE','TAKE'],points=[7.5,22.5,7.5,22.5])]))


class NamesTest(unittest.TestCase):
    def test_constants(self):
        for names, values in ((robot.ITEMS,Item),(robot.TILES,Tile),
                              (robot.ACTIONS,Operation),(robot.EVENTS,EventType),
                              (robot.PHASES,Phase),(robot.LAYOUTS,Layout)):
            for code in values:
                self.assertIs(getattr(names,code.name),code)

    def test_map(self):
        r=state()
        self.assertIs(r.item_here,r.ITEMS.GEM)
        self.assertIs(r.item_at((4,1)),r.ITEMS.STATION)
        self.assertIs(r.tile((4,1)),r.TILES.STATION)
        self.assertIs(r.look(r.move.up),r.ITEMS.WALL)
        self.assertIs(r.look(r.move.down),None)
        self.assertIs(r.direction_to_nearest(r.ITEMS.COIN),r.move.right)
        self.assertIs(r.direction_to_nearest(r.ITEMS.STATION),r.move.right)
        self.assertIs(r.direction_to_nearest(r.ITEMS.ROBOT),r.move.right)
        data=r.raw
        data['robots'][0]['pos']=[3,1]
        r=State(data)
        self.assertIs(r.look(r.move.right),r.ITEMS.STATION)
        self.assertIsNone(r.direction_to_nearest(r.ITEMS.STATION))
        self.assertFalse(r.can_move(r.move.right))
        self.assertTrue(r.station_ready)
        self.assertIs(r.layout,r.LAYOUTS.MAZE)
        self.assertIs(r.status,r.PHASES.PAUSED)
        self.assertEqual(Board(dict(data,robots=[],status='lobby')).robots,{})

    def test_history(self):
        r=state()
        self.assertIs(r.leader.item,r.ITEMS.KEY)
        self.assertEqual(r.leader.score,22.5)
        self.assertEqual(r.leader['id'],r.leader.id)
        self.assertIs(r.actions[2].op,r.ACTIONS.MOVE)
        self.assertIs(r.players[1].last_action.direction,r.move.east)
        self.assertEqual(r.messages[0].sender,2)
        self.assertEqual(r.messages[0].text,'Hi')
        self.assertIs(r.events[0].type,r.EVENTS.GROUP)
        self.assertIs(r.events[0].actions[1],r.ACTIONS.TAKE)
        self.assertEqual(r.events[0].points_for(1),7.5)
