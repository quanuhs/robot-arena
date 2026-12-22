import unittest
import json
from urllib.parse import urlsplit
from threading import Thread
from http.client import HTTPConnection
from unittest.mock import patch
from robotic.practice import _server
import robotic


def choose(robot):
    robot.memory["count"] = robot.memory.get("count", 0) + 1
    return robot.move.east


def frame(tick):
    return dict(me=1, match='example', tick=tick, events=[], messages=[],
                grid=['#####', '#...#', '#####'], timers=[], items=[],
                robots=[dict(id=1, pos=[1, 1])], status='running',
                active=True, submitted=False)


class PracticeTest(unittest.TestCase):
    def test_local(self):
        server, url = _server(choose)
        parts = urlsplit(url)
        self.assertEqual(parts.hostname, "127.0.0.1")
        with server:
            Thread(target=server.serve_forever, daemon=True).start()
            try:
                c = HTTPConnection(parts.netloc, timeout=4)
                c.request("GET", parts.path)
                self.assertIn(b"Practice.mount", c.getresponse().read())
                headers = {"Content-Type": "application/json", "Origin": "http://" + parts.netloc}
                for tick, count in [(0,1),(1,2),(0,1)]:
                    c.request("POST", parts.path, json.dumps(frame(tick)), headers)
                    data = json.loads(c.getresponse().read())
                    self.assertEqual(data["action"], {"op":"MOVE","dir":"E"})
                    self.assertEqual(data["detail"], "count = " + str(count))
                c.request("POST", parts.path, "{}", {"Origin":"https://example.com"})
                self.assertEqual(c.getresponse().status, 403)
                c.close()
            finally:
                server.shutdown()

    @patch("robot_arena.connect")
    def test_memory(self, connect):
        ws = connect.return_value.__enter__.return_value
        ws.recv.side_effect = [json.dumps(frame(0)), json.dumps(frame(1)),
                               json.dumps(dict(frame(0),match="other")),StopIteration()]
        seen=[]
        def record(r):
            action=choose(r)
            seen.append(r.memory["count"])
            return action
        with self.assertRaises(StopIteration):
            robotic.Robot("http://example.org", "test").declare(record)
        self.assertEqual(seen,[1,2,1])
