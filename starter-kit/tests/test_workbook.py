import argparse
import contextlib
import http.server
import io
import json
import os
import re
import stat
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import workbook

GOOD = {"Name": "kitchen-laptop", "What it is": "Kitchen laptop", "System": "Linux", "Habit": "sleeps", "Main role": "Everyday computer",
        "Hardware address (MAC)": "00:11:22:33:44:55", "Mesh name": "secret-host", "Fixed address": "192.0.2.9",
        "Check port": "22", "May be woken": "no", "Notes": "Ask kitchen-laptop at 192.0.2.77"}
BIG = {"Name": "big-desktop", "What it is": "Office desktop", "Main role": "Hub", "Second role": "Local AI", "Third role": "hub",
       "More roles": "Media, my own role; Voice assistant", "AI model": "llama3.2:3b", "Model": "Tower 9", "Serial number": "SERIAL-55555", "Memory (GB)": "128", "Graphics card": "24 GB"}


def fill(path, machines, settings=()):
    """Write a workbook the way a spreadsheet program does: shared strings and real numbers."""
    parts, shared = workbook.blank(), []

    def put(sheet, ref, value):
        if value.isdigit():
            new = f'<c r="{ref}" s="3"><v>{value}</v></c>'
        else:
            shared.append(value)
            new = f'<c r="{ref}" s="3" t="s"><v>{len(shared) - 1}</v></c>'
        name = f"xl/worksheets/sheet{sheet}.xml"
        parts[name], count = re.subn(rf'<c r="{ref}" [^>]*?(?:/>|>.*?</c>)', new, parts[name])
        assert count == 1

    for n, machine in enumerate(machines, 3):
        for i, (heading, _, _) in enumerate(workbook.COLUMNS):
            if machine.get(heading):
                put(3, f"{workbook.column(i)}{n}", machine[heading])
    keys = [key for key, _, _ in workbook.SETTINGS]
    for key, value in dict(settings).items():
        put(2, f"B{keys.index(key) + 2}", value)
    parts["xl/sharedStrings.xml"] = f'<sst xmlns="{workbook.MAIN}">' + "".join(f"<si><r><t>{workbook.escape(s)}</t></r></si>" for s in shared) + "</sst>"
    with zipfile.ZipFile(path, "w") as book:
        for name, xml in parts.items():
            book.writestr(name, xml)


class WorkbookTests(unittest.TestCase):
    def setUp(self):
        base = tempfile.TemporaryDirectory(dir=Path.home())
        self.addCleanup(base.cleanup)
        self.dir = Path(base.name)
        self.book, self.out = self.dir / "my.xlsx", self.dir / "config"

    def test_shipped_file_matches_the_script(self):
        workbook.write_blank(self.book)
        with zipfile.ZipFile(self.book) as new, zipfile.ZipFile(ROOT / "fleet-workbook.xlsx") as shipped:
            self.assertEqual({n: new.read(n) for n in new.namelist()}, {n: shipped.read(n) for n in shipped.namelist()})

    def test_blank_workbook_is_refused(self):
        workbook.write_blank(self.book)
        with self.assertRaisesRegex(workbook.Problem, "empty"):
            workbook.load(self.book)

    def test_build_writes_private_working_config(self):
        fill(self.book, [GOOD, BIG], {"ntfy topic": "generate"})
        workbook.build(self.book, self.out)
        node = json.loads((self.out / "fleet_manifest.json").read_text())["nodes"][0]
        self.assertEqual((node["macs"], node["probe_port"], node["wake_required"]), (["00:11:22:33:44:55"], 22, False))
        self.assertRegex((self.out / "fleet.env").read_text(), r"NTFY_TOPIC=fleet-[0-9a-f]{32}\n")
        for name in ("fleet.env", "fleet_manifest.json"):
            self.assertEqual(stat.S_IMODE(os.stat(self.out / name).st_mode), 0o600)
        with self.assertRaisesRegex(workbook.Problem, "already exists"):
            workbook.build(self.book, self.out)
        workbook.build(self.book, self.out, replace=True)

    def test_every_mistake_is_reported_and_nothing_is_written(self):
        fill(self.book, [{**GOOD, "Hardware address (MAC)": "0.5", "Check port": "99999"},
                         {"Name": "Bad Name!", "What it is": "Thing"}, BIG], {"Network name": "a$(b)"})
        with self.assertRaises(workbook.Problem) as caught:
            workbook.build(self.book, self.out)
        for words in ("row 3: the hardware", "row 3: the check port", "row 4: the name", "row 4: add a", "network name"):
            self.assertIn(words, str(caught.exception))
        self.assertFalse(self.out.exists())

    def test_brief_leaves_private_values_out(self):
        fill(self.book, [GOOD, BIG], {"ntfy topic": "my-secret-topic", "Network name": "Elm Street", "My goal": "Watch Elm Street, mail me@example.com",
                                 "Never touch": "fe80::1 and 00-11-22-33-44-55 and my-secret-topic"})
        text = workbook.brief(*workbook.load(self.book))
        self.assertIn("Kitchen laptop", text)
        for value in ("kitchen-laptop", "secret-host", "192.0.2", "00:11", "00-11", "my-secret-topic", "Elm Street", "example.com", "fe80"):
            self.assertNotIn(value, text)

    def test_one_machine_can_have_many_roles(self):
        strong = {**GOOD, "Second role": "Media", "More roles": "Spare"}
        fill(self.book, [BIG, strong])
        settings, machines = workbook.load(self.book)
        self.assertEqual(workbook.roles_of(machines[0]), ["Hub", "Local AI", "Media", "my own role", "Voice assistant"])
        nodes = workbook.convert(settings, machines)[0]["nodes"]
        self.assertEqual([n["name"] for n in nodes], ["kitchen-laptop"])   # the hub does not check itself
        self.assertEqual(nodes[0]["roles"], ["Everyday computer", "Media", "Spare"])
        self.assertIn("| Office desktop | Hub, Local AI, Media, my own role, Voice assistant |", workbook.brief(settings, machines))

    def test_ai_models_become_a_swarm(self):
        fill(self.book, [BIG, {**GOOD, "AI model": "qwen2.5:7b"}])
        workbook.build(self.book, self.out)
        self.assertEqual(json.loads((self.out / "swarm.json").read_text())["members"], [
            {"name": "big-desktop", "address": "127.0.0.1", "model": "llama3.2:3b"},
            {"name": "kitchen-laptop", "address": "secret-host", "model": "qwen2.5:7b"}])
        self.assertEqual(stat.S_IMODE(os.stat(self.out / "swarm.json").st_mode), 0o600)
        for wrong in ({"AI model": "big:cloud"}, {"AI model": "ok", "Mesh name": "", "Fixed address": ""}):
            fill(self.book, [BIG, {**GOOD, **wrong}])
            with self.assertRaisesRegex(workbook.Problem, "row 4"):
                workbook.build(self.book, self.out, replace=True)

    def test_exactly_one_hub(self):
        for machines, words in (([GOOD], "exactly one"), ([BIG, {**GOOD, "Main role": "Hub"}], "alert twice"), ([BIG], "at least one machine")):
            fill(self.book, machines)
            with self.assertRaisesRegex(workbook.Problem, words):
                workbook.convert(*workbook.load(self.book))

    def args(self, to, **more):
        return argparse.Namespace(**{"to": to, "model": "m", "save_as": None, "server": "http://127.0.0.1:1", "yes": False, **more})

    def quiet(self, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            return workbook.send(*args, **kwargs), out.getvalue()

    def test_nothing_is_sent_without_a_yes(self):
        def closed(_):
            raise EOFError
        with mock.patch.object(workbook.subprocess, "run", side_effect=AssertionError), \
                mock.patch.object(workbook.urllib.request, "urlopen", side_effect=AssertionError):
            for to in ("clipboard", "vscode", "ollama"):
                for reply in (lambda _: "", lambda _: "no", closed):
                    result, shown = self.quiet("THE BRIEF", self.args(to), ask=reply)
                    self.assertEqual(result, "Nothing was sent.")
                    self.assertIn("THE BRIEF", shown)

    def test_clipboard_and_vscode_commands(self):
        with mock.patch.object(workbook.shutil, "which", side_effect=lambda name: name in ("xclip", "code")), \
                mock.patch.dict(os.environ, {"DISPLAY": ":0"}), mock.patch.object(workbook, "ROOT", self.dir), \
                mock.patch.object(workbook.subprocess, "run") as run:
            self.quiet("BRIEF", self.args("clipboard", yes=True))
            self.assertEqual((run.call_args.args[0][0], run.call_args.kwargs["input"]), ("xclip", b"BRIEF"))
            self.quiet("BRIEF", self.args("vscode", yes=True))
            command = run.call_args.args[0]
            self.assertEqual(command[:4], ["code", "chat", "--mode", "ask"])
            self.assertEqual(Path(command[5]).read_text(), "BRIEF")

    def test_ollama_ask_and_save(self):
        seen = []

        class Fake(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                seen.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                self.send_response(200)
                self.end_headers()
                lines = [{"status": "success"}] if self.path == "/api/create" else [{"message": {"content": "Hel"}}, {"message": {"content": "lo"}, "done": True}]
                self.wfile.write(b"".join(json.dumps(line).encode() + b"\n" for line in lines))

            def log_message(self, *_):
                pass

        with http.server.HTTPServer(("127.0.0.1", 0), Fake) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            address = f"http://127.0.0.1:{server.server_port}"
            _, shown = self.quiet("BRIEF", self.args("ollama", server=address, yes=True))
            result, _ = self.quiet("BRIEF", self.args("ollama", server=address, yes=True, save_as="my-fleet"))
            server.shutdown()
        self.assertEqual(shown, "Hello")
        self.assertIn("ollama run my-fleet", result)
        self.assertEqual([path for path, _ in seen], ["/api/chat", "/api/create"])
        self.assertEqual(seen[1][1], {"model": "my-fleet", "from": "m", "system": "BRIEF"})
        with self.assertRaisesRegex(workbook.Problem, "Is it running"):
            self.quiet("BRIEF", self.args("ollama", yes=True))

    def test_not_a_workbook(self):
        self.book.write_text("hello")
        with self.assertRaisesRegex(workbook.Problem, "cannot read"):
            workbook.load(self.book)


if __name__ == "__main__":
    unittest.main()
