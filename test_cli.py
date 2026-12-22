import unittest
from unittest.mock import patch
from pathlib import Path
import robotic.__main__ as cli


class LocalLaunch(unittest.TestCase):
    @patch.object(cli, "test")
    def test_launch(self, start):
        with patch("sys.argv", ["robotic"]):
            cli.main()
        start.assert_called_once_with(cli.demo)
        with patch("sys.argv", ["robotic", str(Path(__file__).resolve().parents[1]/"bot.py")]):
            cli.main()
        self.assertEqual(start.call_args.args[0].__name__, "decide")

    @patch.object(cli.webbrowser, "open")
    def test_docs(self, browser):
        with patch("sys.argv", ["robotic", "--docs"]):
            cli.main()
        self.assertTrue(browser.call_args.args[0].endswith("/guide.html"))
        self.assertTrue(Path(cli.__file__).with_name("guide.html").is_file())
