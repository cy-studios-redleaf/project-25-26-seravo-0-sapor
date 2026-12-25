import re
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parent.parent / "browser" / "save-chat.user.js").read_text(encoding="utf-8")
HEADER, CODE = SCRIPT.split("// ==/UserScript==")


class UserscriptTests(unittest.TestCase):
    def test_runs_only_on_named_chat_sites(self):
        sites = re.findall(r"@(?:match|include)\s+(\S+)", HEADER)
        self.assertTrue(sites)
        for site in sites:
            self.assertRegex(site, r"^https?://[a-z0-9][a-z0-9.-]*(:\d+)?/")

    def test_has_no_way_to_send_data_out(self):
        self.assertIn("@grant        none", HEADER)
        self.assertNotIn("@require", HEADER)
        for word in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "GM_", "GM.", "innerHTML", "eval(", ".src", "submit("):
            self.assertNotIn(word, CODE)


if __name__ == "__main__":
    unittest.main()
