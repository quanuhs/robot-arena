import os
import unittest
from unittest.mock import patch
import robotic


class PublicApiTests(unittest.TestCase):
    def test_strategy(self):
        client = robotic.Robot(" http://example.org:86 ", token=" test ")
        self.assertEqual(client.key, "test")
        self.assertEqual(client.url, "ws://example.org:86/api/v1/ws")
        def decide(state: robotic.State) -> robotic.Decision:
            return client.share
        with patch.object(client, "run") as run:
            client.declare(decide)
            run.assert_called_once_with(decide)

    def test_constant_command(self):
        client = robotic.Robot("https://example.org", "test")
        for action in (client.move.left, client.share, client.wait):
            with patch.object(client, "run") as run:
                client.declare(action)
                self.assertEqual(run.call_args.args[0](None), action)

    @patch.dict(os.environ, {}, clear=True)
    @patch("getpass.getpass", return_value="sample")
    def test_prompt(self, prompt):
        client = robotic.Robot("http://example.org:86")
        self.assertEqual(client.key, "sample")
        prompt.assert_called_once()
