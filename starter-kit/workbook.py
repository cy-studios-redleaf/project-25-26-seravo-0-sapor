#!/usr/bin/env python3
"""Turn a filled-in spreadsheet into a working setup, or give it to an AI assistant.

  python3 workbook.py build my-fleet.xlsx                   write the settings the kit needs
  python3 workbook.py brief my-fleet.xlsx                   print a description that is meant to be shared
  python3 workbook.py send  my-fleet.xlsx --to clipboard    copy it, to paste into any web chat
  python3 workbook.py send  my-fleet.xlsx --to vscode       open it in the VS Code chat
  python3 workbook.py send  my-fleet.xlsx --to ollama --model llama3.2
  python3 workbook.py new   blank.xlsx                      write a fresh blank workbook

In a terminal, brief also feeds any command that reads text:
  python3 workbook.py brief my-fleet.xlsx | claude -p "Review my fleet"

Copy fleet-workbook.xlsx to my-fleet.xlsx first and fill that in. Keep it private:
it holds your real addresses. The brief leaves addresses, names and topics out, but
read it yourself. send always shows it and asks before anything leaves this script.
"""
import argparse
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

import fleetctl  # noqa: E402
import resolver  # noqa: E402

MAX_BYTES = 5_000_000
ROWS = 60
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE = "http://schemas.openxmlformats.org/package/2006/"

SETTINGS = [
    ("Network name", "home", "Shown on every alert. Letters, numbers, spaces and dashes."),
    ("ntfy topic", "", "Your private alert channel. Type: generate   to get a random one. Empty means practice mode: nothing is sent."),
    ("ntfy server", "https://ntfy.sh", "Leave as it is unless you run your own."),
    ("Wake broadcast address", "", "Only needed if a machine may be woken. Often your network address ending in .255"),
    ("My goal", "Tell my phone when a machine goes offline.", "One sentence. Used in the brief."),
    ("Never touch", "", "Anything an assistant must leave alone. Used in the brief."),
]
ROLE_COLUMNS = ("Main role", "Second role", "Third role", "More roles")
HUB = "Hub"
ROLES = [
    (HUB, "Checks the others and sends the alerts. Exactly one machine, Linux, always on.", "Included in this kit"),
    ("Everyday computer", "Someone uses it. It may sleep or travel.", "The kit can check it"),
    ("Local AI", "Runs a language model. Wants a graphics card or plenty of memory. Several can share the work.", "You add Ollama; swarm.py shares the work"),
    ("Voice assistant", "Listens and answers. Best near the Local AI.", "You add this"),
    ("Backup and archive", "Keeps copies. Best not to share a disk with anything it protects.", "You add this"),
    ("File server", "Shares files with the house.", "You add this"),
    ("Home automation", "Lights, sensors and plugs.", "You add this, for example Home Assistant"),
    ("Media", "Films, music and photos.", "You add this"),
    ("Camera recorder", "Stores video at home.", "You add this"),
    ("Firewall or router", "Guards the edge. Best left to do only that.", "You add this"),
    ("Creative or games", "Heavy work, usually asleep.", "The kit can wake it, if you allow it"),
    ("Spare", "Steps in when another machine fails.", "You add this"),
]
COLUMNS = [
    ("Name", 18, "Short, lower case: big-desktop"), ("What it is", 24, "Desktop in the office"),
    ("Main role", 20, "Pick, or type your own"), ("Second role", 20, "If it has one"), ("Third role", 20, "If it has one"),
    ("More roles", 24, "Any others, with commas"), ("System", 14, "Linux, Windows, ..."), ("Habit", 13, "Pick one"),
    ("AI model", 22, "Ollama name, if it runs one"), ("Memory (GB)", 13, "For the brief"), ("Graphics card", 20, "For the brief"),
    ("Hardware address (MAC)", 24, "Best way to find it"), ("Mesh name", 18, "If you use Tailscale"),
    ("Fixed address", 18, "Last resort"), ("Check port", 12, "22 SSH, 3389 Windows"),
    ("May be woken", 14, "yes or no"), ("Model", 22, "Exact, from the label or settings"), ("Serial number", 20, "Stays on this computer"), ("Firmware", 18, "BIOS or firmware version"), ("Notes", 34, "For the brief"),
]
HELP = [
    "Your fleet, in one workbook", "",
    "1.  Save a copy as my-fleet.xlsx. That name is ignored by Git, so it cannot be published by accident.",
    "2.  Fill in the Settings sheet.",
    "3.  Fill in the Machines sheet, one row for each machine. One machine can have several roles: a single strong computer can do almost everything.",
    "     If a machine runs a local AI model, write its Ollama name under AI model. Two or more can share the work.",
    "     Give one machine the role Hub. Every other machine needs at least one of: hardware address, mesh name, fixed address.",
    "4.  In the starter-kit folder, run:   python3 workbook.py build my-fleet.xlsx",
    "5.  Then try it, without sending anything:   python3 src/fleet_poll.py --manifest config/fleet_manifest.json", "",
    "Want help from an AI assistant?",
    "To paste into a web chat:   python3 workbook.py send my-fleet.xlsx --to clipboard",
    "To open in VS Code:   python3 workbook.py send my-fleet.xlsx --to vscode",
    "To use a model on your own computer:   python3 workbook.py send my-fleet.xlsx --to ollama --model llama3.2",
    "Do not upload this workbook to an online assistant. It holds your real addresses. The brief leaves them out.", "",
    "○ ///",
]


class Problem(ValueError):
    pass


# ---------- writing the blank workbook ----------

def column(index):
    return chr(65 + index)


def cell(ref, text, style=0):
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{escape(text)}</t></is></c>' if text else f'<c r="{ref}" s="{style}"/>'


def sheet(rows, widths, pane=False, choices=()):
    cols = "".join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(widths, 1))
    view = '<pane ySplit="2" topLeftCell="A3" activePane="bottomLeft" state="frozen"/>' if pane else ""
    checks = "".join(f'<dataValidation type="list" allowBlank="1" showErrorMessage="{strict}" sqref="{ref}"><formula1>{values}</formula1></dataValidation>'
                     for ref, values, strict in choices)
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="{MAIN}"><sheetViews><sheetView workbookViewId="0" showGridLines="0">{view}</sheetView></sheetViews>'
            f'<cols>{cols}</cols><sheetData>' + "".join(f'<row r="{n}">{"".join(cells)}</row>' for n, cells in enumerate(rows, 1)) + "</sheetData>"
            + (f'<dataValidations count="{len(choices)}">{checks}</dataValidations>' if choices else "") + "</worksheet>")


def blank():
    """Return {path: xml} for the blank workbook. Entry cells are text, so 00:11:22 stays 00:11:22."""
    start = [[cell(f"A{n}", text, 1 if n == 1 else 5)] for n, text in enumerate(HELP, 1)]
    settings = [[cell(f"{column(i)}1", t, 2) for i, t in enumerate(("Setting", "Your answer", "What it is for"))]]
    settings += [[cell(f"A{n}", key, 4), cell(f"B{n}", value, 3), cell(f"C{n}", note, 5)] for n, (key, value, note) in enumerate(SETTINGS, 2)]
    machines = [[cell(f"{column(i)}1", name, 2) for i, (name, _, _) in enumerate(COLUMNS)],
                [cell(f"{column(i)}2", hint, 6) for i, (_, _, hint) in enumerate(COLUMNS)]]
    machines += [[cell(f"{column(i)}{n}", "", 3) for i in range(len(COLUMNS))] for n in range(3, ROWS + 3)]
    roles = [[cell(f"{column(i)}1", t, 2) for i, t in enumerate(("Role", "What it does", "Does this kit do it?"))]]
    roles += [[cell(f"A{n}", role, 4), cell(f"B{n}", what, 5), cell(f"C{n}", kit, 5)] for n, (role, what, kit) in enumerate(ROLES, 2)]
    names = ("Start here", "Settings", "Machines", "Roles")
    font = '<font><sz val="{}"/><color rgb="{}"/><name val="Calibri"/>{}</font>'
    fill = '<fill><patternFill patternType="solid"><fgColor rgb="{}"/></patternFill></fill>'
    line = "".join(f'<{side} style="thin"><color rgb="FFC3D0DF"/></{side}>' for side in ("left", "right", "top", "bottom"))
    xf = '<xf numFmtId="{}" fontId="{}" fillId="{}" borderId="{}" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>'
    styles = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="{MAIN}"><fonts count="5">'
              + font.format(11, "FF14233A", "") + font.format(20, "FF17324F", "<b/>") + font.format(11, "FFFFFFFF", "<b/>")
              + font.format(11, "FF14233A", "<b/>") + font.format(10, "FF4C627D", "<i/>")
              + '</fonts><fills count="5"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
              + fill.format("FF17324F") + fill.format("FFFFF8E8") + fill.format("FFEAF2FC")
              + f'</fills><borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border><border>{line}<diagonal/></border></borders>'
              + '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="7">'
              + "".join(xf.format(*v) for v in ((0, 0, 0, 0), (0, 1, 0, 0), (0, 2, 2, 1), (49, 0, 3, 1), (0, 3, 4, 1), (0, 0, 0, 0), (0, 4, 4, 1)))
              + "</cellXfs></styleSheet>")
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    kind = "application/vnd.openxmlformats-officedocument.spreadsheetml."
    headings = [name for name, _, _ in COLUMNS]

    def span(name):
        letter = column(headings.index(name))
        return f"{letter}3:{letter}{ROWS + 2}"

    return {
        "[Content_Types].xml": head + f'<Types xmlns="{PACKAGE}content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
        + f'<Override PartName="/xl/workbook.xml" ContentType="{kind}sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="{kind}styles+xml"/>'
        + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{kind}worksheet+xml"/>' for i in (1, 2, 3, 4)) + "</Types>",
        "_rels/.rels": head + f'<Relationships xmlns="{PACKAGE}relationships"><Relationship Id="rId1" Type="{REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": head + f'<workbook xmlns="{MAIN}" xmlns:r="{REL}"><sheets>' + "".join(f'<sheet name="{n}" sheetId="{i}" r:id="rId{i}"/>' for i, n in enumerate(names, 1)) + "</sheets></workbook>",
        "xl/_rels/workbook.xml.rels": head + f'<Relationships xmlns="{PACKAGE}relationships">' + "".join(f'<Relationship Id="rId{i}" Type="{REL}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in (1, 2, 3, 4)) + f'<Relationship Id="rId5" Type="{REL}/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": styles,
        "xl/worksheets/sheet1.xml": sheet(start, [110]),
        "xl/worksheets/sheet2.xml": sheet(settings, [26, 44, 70]),
        "xl/worksheets/sheet3.xml": sheet(machines, [w for _, w, _ in COLUMNS], True,
                                          [(span("Habit"), '"always on,sleeps,moves"', 1), (span("May be woken"), '"yes,no"', 1)]
                                          + [(span(name), f"Roles!$A$2:$A${len(ROLES) + 1}", 0) for name in ROLE_COLUMNS[:3]]),
        "xl/worksheets/sheet4.xml": sheet(roles, [24, 72, 44]),
    }


def write_blank(path):
    with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED) as book:
        for name, xml in blank().items():
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))   # fixed date: the same bytes every time
            info.compress_type = zipfile.ZIP_DEFLATED
            book.writestr(info, xml)


# ---------- reading a filled-in workbook ----------

def part(book, name):
    if book.getinfo(name).file_size > MAX_BYTES:
        raise Problem("the workbook is unexpectedly large")
    data = book.read(name)
    if b"<!DOCTYPE" in data:
        raise Problem("the workbook contains unsupported content")
    return ElementTree.fromstring(data)


def text_of(node):
    return "".join(t.text or "" for t in node.iter(f"{{{MAIN}}}t"))


def read(path):
    """Return {sheet name: {(row, column): text}}."""
    try:
        with zipfile.ZipFile(path) as book:
            shared = [text_of(si) for si in part(book, "xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in book.namelist() else []
            targets = {r.get("Id"): r.get("Target") for r in part(book, "xl/_rels/workbook.xml.rels")}
            result = {}
            for item in part(book, "xl/workbook.xml").iter(f"{{{MAIN}}}sheet"):
                target = targets[item.get(f"{{{REL}}}id")].lstrip("/")
                cells = {}
                for c in part(book, target if target.startswith("xl/") else "xl/" + target).iter(f"{{{MAIN}}}c"):
                    letters, digits = re.fullmatch(r"([A-Z]+)(\d+)", c.get("r")).groups()
                    value = c.find(f"{{{MAIN}}}v")
                    if c.get("t") == "inlineStr":
                        text = text_of(c)
                    elif value is None or value.text is None:
                        continue
                    else:
                        text = shared[int(value.text)] if c.get("t") == "s" else value.text
                    if text.strip():
                        cells[int(digits), letters] = " ".join(text.split())
                result[item.get("name")] = cells
            return result
    except (OSError, zipfile.BadZipFile, KeyError, IndexError, AttributeError, ElementTree.ParseError) as exc:
        raise Problem(f"cannot read {path} as an .xlsx workbook") from exc


def load(path):
    """Return (settings, machines). Machines are dicts keyed by column heading, plus 'row'."""
    book = read(path)
    if not {"Settings", "Machines"} <= book.keys():
        raise Problem("the workbook needs the Settings and Machines sheets")
    settings = {text: book["Settings"].get((row, "B"), "") for (row, col), text in book["Settings"].items() if col == "A" and row > 1}
    machines = []
    for row in sorted({row for row, _ in book["Machines"] if row > 2}):
        entry = {name: book["Machines"].get((row, column(i)), "") for i, (name, _, _) in enumerate(COLUMNS)}
        machines.append({**entry, "row": row})
    if not machines:
        raise Problem("the Machines sheet is empty")
    return settings, machines


def roles_of(machine):
    """Every role of one machine, in order, without repeats."""
    listed = [machine[c] for c in ROLE_COLUMNS[:3]] + re.split(r"[,;]", machine["More roles"])
    found = {}
    for role in filter(None, map(str.strip, listed)):
        found.setdefault(role.lower(), role)
    return list(found.values())


def is_hub(machine):
    return HUB.lower() in (role.lower() for role in roles_of(machine))


# ---------- turning it into configuration ----------

def convert(settings, machines):
    """Return (manifest, env text). Raises Problem listing every mistake at once."""
    problems, nodes, seen = [], [], set()
    hubs = sum(map(is_hub, machines))
    if hubs != 1:
        problems.append("Machines: give exactly one machine the role Hub" + (". Two hubs would send every alert twice" if hubs else ""))
    for m in machines:
        where, name = f"Machines row {m['row']}", m["Name"].lower()
        if not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", name):
            problems.append(f"{where}: the name needs to start with a letter and use only a-z, 0-9 and dashes")
        elif name in seen:
            problems.append(f"{where}: the name {name} is used twice")
        seen.add(name)
        if not m["What it is"]:
            problems.append(f"{where}: say what it is")
        if is_hub(m):   # a machine cannot check itself over the network
            continue
        roles = roles_of(m)
        node = {"name": name, "role": m["What it is"] + (f" ({', '.join(roles)})" if roles else ""), "roles": roles}
        if m["Hardware address (MAC)"]:
            mac = resolver.normalize_mac(m["Hardware address (MAC)"])
            if mac:
                node["macs"] = [mac]
            else:
                problems.append(f"{where}: the hardware address should look like six pairs, 00:11:22:33:44:55")
        for heading, key in (("Mesh name", "mesh_name"), ("Fixed address", "last_known_address")):
            if m[heading]:
                try:
                    node[key] = resolver.validate_address(m[heading])
                except ValueError:
                    problems.append(f"{where}: {heading.lower()} is not usable")
        if not any(m[h] for h in ("Hardware address (MAC)", "Mesh name", "Fixed address")):
            problems.append(f"{where}: add a hardware address, a mesh name or a fixed address")
        port = re.fullmatch(r"(\d{1,5})(?:\.0)?", m["Check port"] or "22")
        if port and 1 <= int(port[1]) <= 65535:
            node["probe_port"] = int(port[1])
        else:
            problems.append(f"{where}: the check port must be a number from 1 to 65535")
        wake = m["May be woken"].lower() or "no"
        if wake not in ("yes", "no"):
            problems.append(f"{where}: may be woken must be yes or no")
        node["wake_required"] = wake == "yes"
        if node["wake_required"] and not node.get("macs"):
            problems.append(f"{where}: waking a machine needs its hardware address")
        nodes.append(node)
    if not nodes and hubs == 1:
        problems.append("Machines: add at least one machine for the hub to watch")
    manifest = {"nodes": nodes}
    if settings.get("Wake broadcast address"):
        manifest["wol_broadcast"] = settings["Wake broadcast address"]
    elif any(node["wake_required"] for node in nodes):
        problems.append("Settings: waking a machine needs the wake broadcast address")
    site = settings.get("Network name") or "home"
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,40}", site):
        problems.append("Settings: the network name can use letters, numbers, spaces and dashes")
    topic = settings.get("ntfy topic", "")
    if topic.lower() == "generate":
        topic = "fleet-" + secrets.token_hex(16)
    elif topic and not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", topic):
        problems.append("Settings: the ntfy topic can use letters, numbers, dashes and underscores")
    server = settings.get("ntfy server") or "https://ntfy.sh"
    if not re.fullmatch(r"https?://[A-Za-z0-9.:-]+", server):
        problems.append("Settings: the ntfy server should look like https://ntfy.sh")
    if problems:
        raise Problem("please fix these and run it again:\n  - " + "\n  - ".join(problems))
    return manifest, f"NTFY_TOPIC={topic}\nNTFY_SERVER={server}\nSITE_NAME={site}\n"


def swarm_of(machines):
    """The machines with an AI model, for swarm.py. The hub talks to its own model directly."""
    members, problems = [], []
    for m in machines:
        if not m["AI model"]:
            continue
        address = "127.0.0.1" if is_hub(m) else m["Mesh name"] or m["Fixed address"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,100}", m["AI model"]) or re.search(r"[:-]cloud$", m["AI model"], re.I):
            problems.append(f"Machines row {m['row']}: the AI model should be the name of a model on that machine, as 'ollama list' shows it")
        elif not address:
            problems.append(f"Machines row {m['row']}: a machine with an AI model needs a mesh name or a fixed address")
        members.append({"name": m["Name"].lower(), "address": address, "model": m["AI model"]})
    if problems:
        raise Problem("please fix these and run it again:\n  - " + "\n  - ".join(problems))
    return members


def build(path, out, replace=False):
    settings, machines = load(path)
    manifest, env = convert(settings, machines)
    members = swarm_of(machines)
    files = {"fleet.env": env.encode(), "fleet_manifest.json": fleetctl.encoded(manifest)}
    try:
        fleetctl.validate_runtime(out, fleetctl.settings({}), supplied=files)   # the same gate a real install uses
    except (fleetctl.Refusal, ValueError) as exc:
        raise Problem(f"the kit refused these settings: {exc}") from exc
    if members:
        files["swarm.json"] = fleetctl.encoded({"members": members})
    existing = [name for name in files if (out / name).exists()]
    if existing and not replace:
        raise Problem(", ".join(existing) + " already exists. Add --replace to overwrite it")
    out.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        temporary = out / f".{name}.{secrets.token_hex(4)}"
        with os.fdopen(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as handle:
            handle.write(data)
        temporary.replace(out / name)
    return manifest, "NTFY_TOPIC=\n" not in env


# ---------- a brief that can be shared ----------

def masked(text, private):
    for value in sorted(private, key=len, reverse=True):
        text = re.sub(rf"(?<![A-Za-z0-9]){re.escape(value)}(?![A-Za-z0-9])", "[private]", text, flags=re.I)
    text = re.sub(r"\S+@\S+|https?://\S+|(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}|\b\d{1,3}(?:\.\d{1,3}){3}\b|(?<![\w:])(?:[0-9A-Fa-f]{0,4}:){2,}[0-9A-Fa-f]{0,4}", "[private]", text)
    return text.replace("|", "/")


def brief(settings, machines):
    secret = ("Name", "Hardware address (MAC)", "Mesh name", "Fixed address", "Serial number")
    private = {m[key] for m in machines for key in secret if len(m[key]) > 2}
    private |= {settings.get(key, "") for key in ("Network name", "ntfy topic", "Wake broadcast address")} - {"", "generate", "home"}
    rows = []
    for n, m in enumerate(machines, 1):
        known = [label for label, key in (("hardware address", secret[1]), ("mesh name", secret[2]), ("fixed address", secret[3])) if m[key]]
        rows.append(f"| machine-{n} | " + " | ".join(masked(v, private) or "not given" for v in (
            m["What it is"], ", ".join(roles_of(m)), m["System"], m["Habit"], m["AI model"], m["Memory (GB)"], m["Graphics card"],
            "none" if is_hub(m) else m["Check port"] or "22", m["May be woken"] or "no", ", ".join(known), m["Model"], m["Firmware"], m["Notes"])) + " |")
    get = lambda key: masked(settings.get(key, ""), private) or "not given"  # noqa: E731
    return f"""# Help me set up my fleet monitor

I am using a small Python kit that checks each machine on a timer, and tells my phone
through ntfy only when something changes. It uses no AI itself and needs no extra packages.

**My goal:** {get("My goal")}
**Never touch:** {get("Never touch")}

| Label | What it is | Roles | System | Habit | AI model | Memory (GB) | Graphics card | Check port | May be woken | Can be found by | Model | Firmware | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}

One machine can have several roles. The one with the role Hub does the checking, so it is not checked itself.

## What I want from you

1. Point out anything missing or risky in this table. Ask me one question at a time.
2. Suggest the right check port for each machine, and which ones should not raise an alert when they sleep or travel.
3. Look at how the roles are shared out. Say which machine is doing too much, which could take on more,
   and which roles should not sit together, such as a backup on the machine it protects. Work with what I have
   before you suggest buying anything. If more than one machine can run a model, say which should read long
   text, which should take short jobs, and which should check the other.
4. Give every change as "machine label, column, new value", so I can type it into my workbook.
5. Then give me a short test plan, using one machine I can safely switch off.

## Rules

- Do not ask for real names, addresses, hardware addresses, passwords or my ntfy topic. I left them out on purpose.
- Do not suggest turning on automatic waking or repairs until I have read a practice run.
- Say so when you are not sure. Take models, serial numbers and firmware versions only from this table or from
  something I paste. Never guess them. Serial numbers are left out on purpose.
- If something I ask could mean more than one machine, list them and ask me which one before you answer.
"""


# ---------- handing the brief to an assistant ----------

QUESTION = "Read my fleet description and start with step 1."
CLIPBOARDS = (("wl-copy", ["wl-copy"], "WAYLAND_DISPLAY"), ("xclip", ["xclip", "-selection", "clipboard"], "DISPLAY"),
              ("xsel", ["xsel", "--clipboard", "--input"], "DISPLAY"), ("pbcopy", ["pbcopy"], None), ("clip.exe", ["clip.exe"], None))


def to_clipboard(text):
    for program, command, needs in CLIPBOARDS:
        if shutil.which(program) and (needs is None or os.environ.get(needs)):
            # These tools stay behind to serve the clipboard, so do not wait on their output.
            subprocess.run(command, input=text.encode("utf-16" if program == "clip.exe" else "utf-8"), check=True, timeout=10,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Copied. Paste it into the assistant of your choice."
    raise Problem("no clipboard program found (wl-copy, xclip or xsel). Use brief, and copy the text from the terminal")


def to_vscode(text):
    if not shutil.which("code"):
        raise Problem("the VS Code command 'code' was not found")
    path = ROOT / "state" / "fleet-brief.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8")
    subprocess.run(["code", "chat", "--mode", "ask", "--add-file", str(path), QUESTION], check=True, timeout=60)
    return f"Opened in the VS Code chat. The brief is also in {path}"


def ollama(server, path, payload):
    """Yield each JSON line of the reply."""
    request = urllib.request.Request(server + path, json.dumps(payload).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=600) as reply:
            for line in reply:
                part_ = json.loads(line)
                if part_.get("error"):
                    raise Problem(f"Ollama said: {part_['error']}")
                yield part_
    except urllib.error.HTTPError as exc:
        raise Problem(f"Ollama said: {exc.read(500).decode('utf-8', 'replace')}") from exc
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise Problem(f"no usable answer from Ollama at {server}. Is it running?") from exc


def to_ollama(text, server, model, save_as=None):
    if save_as:
        for _ in ollama(server, "/api/create", {"model": save_as, "from": model, "system": text}):
            pass
        return f"Saved. Talk to it any time with:  ollama run {save_as}"
    if len(text) > 12000:
        print("This is a long brief. A small model may miss some of it.", file=sys.stderr)
    for piece in ollama(server, "/api/chat", {"model": model, "options": {"num_ctx": 8192}, "messages": [
            {"role": "system", "content": text}, {"role": "user", "content": QUESTION}]}):
        print(piece.get("message", {}).get("content", ""), end="", flush=True)
    return "\n\nThis is advice from a model. Check it before you change anything."


def send(text, args, ask=input):
    server = args.server.rstrip("/")
    if args.to == "ollama":
        if not args.model:
            raise Problem("add --model with the name of a model you have. 'ollama list' shows them")
        if not re.fullmatch(r"https?://[A-Za-z0-9.:\[\]-]+", server):
            raise Problem("the server should look like http://127.0.0.1:11434")
        if args.save_as and not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", args.save_as):
            raise Problem("use lower case letters, numbers, dots and dashes for --save-as")
    where = {"clipboard": "your clipboard", "vscode": "the VS Code chat, which may use an online model",
             "ollama": f"the model {args.model} at {server}"}[args.to]
    if not args.yes:
        print(text)
        print("-" * 60)
        try:
            answer = ask(f"Send the text above to {where}? Look for anything private first. [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            return "Nothing was sent."
    if args.to == "clipboard":
        return to_clipboard(text)
    if args.to == "vscode":
        return to_vscode(text)
    return to_ollama(text, server, args.model, args.save_as)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("build", "brief", "send", "new"))
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "config", help="where build writes (default: config/)")
    parser.add_argument("--replace", action="store_true", help="overwrite existing configuration")
    parser.add_argument("--to", choices=("clipboard", "vscode", "ollama"), help="where send puts the brief")
    parser.add_argument("--model", help="Ollama model name")
    parser.add_argument("--save-as", help="with ollama: keep your fleet as a named model instead of asking once")
    parser.add_argument("--server", default="http://127.0.0.1:11434", help="Ollama address (default: this computer)")
    parser.add_argument("--yes", action="store_true", help="send without showing the text and asking")
    args = parser.parse_args(argv)
    if args.action == "send" and not args.to:
        parser.error("send needs --to clipboard, vscode or ollama")
    try:
        if args.action == "new":
            write_blank(args.workbook)
            print(f"Wrote {args.workbook}")
        elif args.action == "brief":
            print(brief(*load(args.workbook)))
            print("Read this through before you share it.", file=sys.stderr)
        elif args.action == "send":
            print(send(brief(*load(args.workbook)), args))
        else:
            manifest, sends = build(args.workbook, args.out.absolute(), args.replace)
            print(f"Ready: {len(manifest['nodes'])} machine(s) to watch, written to {args.out}")
            print("Alerts: " + ("your topic is in fleet.env. Subscribe to it in the ntfy app." if sends else "practice mode, because no ntfy topic is set."))
            if (args.out / "swarm.json").exists():
                print("Your AI models are listed too. Measure them with:  python3 swarm.py check")
            print("Try it, sending nothing:  python3 src/fleet_poll.py --manifest config/fleet_manifest.json")
    except (Problem, OSError, subprocess.SubprocessError) as exc:
        print(f"workbook: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
