import contextlib
import io
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import demo


class DemoTests(unittest.TestCase):
    def test_alerts_only_on_changes(self):
        kinds = [[(kind, name) for kind, name, _, _ in alerts] for _, _, _, alerts in demo.night()]
        self.assertEqual(kinds, [[], [], [("node_down", "archivist")], [], [("node_down", "scout")],
                                 [("node_up", "archivist")], [("node_up", "scout")]])

    def test_runs_without_network_or_writes(self):
        out = io.StringIO()
        with mock.patch.object(socket, "socket", side_effect=AssertionError("network used")), \
                mock.patch.object(Path, "write_text", side_effect=AssertionError("file written")), \
                contextlib.redirect_stdout(out):
            self.assertEqual(demo.main(["--fast"]), 0)
            self.assertEqual(demo.main(["--fast", "--sing"]), 0)
        self.assertIn("7 checks, 4 phone alerts", out.getvalue())


if __name__ == "__main__":
    unittest.main()
