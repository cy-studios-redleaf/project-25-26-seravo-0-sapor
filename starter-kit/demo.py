#!/usr/bin/env python3
"""Watch a pretend fleet have a bad night. No setup, no network, no files kept.

  python3 demo.py            about 20 seconds, paced so you can read it
  python3 demo.py --fast     the same, without the pauses

The machines are invented, but the decisions are real: this feeds made-up probe
results to the same poll_once() that watches a real fleet.
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import fleet_poll  # noqa: E402
import ntfy_notify as ntfy  # noqa: E402

FLEET = [("hub", "Always-on brain", True), ("scout", "Kitchen laptop", True),
         ("medic", "Travel laptop", True), ("archivist", "Backup disk box", True)]
NODES = [{"name": name, "role": role, "last_known_address": f"192.0.2.{n}", "probe_port": 22}
         for n, (name, role, _) in enumerate(FLEET, 1)]   # 192.0.2.x is reserved for examples
NIGHT = [
    ("22:00", (), "First look. The kit learns what normal is, so it stays quiet."),
    ("22:05", (), "Nothing changed, so nothing is sent."),
    ("02:15", ("archivist",), "The backup box drops off the network."),
    ("02:20", ("archivist",), "Still down. You already know, so your phone stays silent."),
    ("02:25", ("archivist", "scout"), "Now a second machine goes."),
    ("06:40", ("scout",), "The backup box returns."),
    ("06:45", (), "Everything is back before breakfast."),
]


def clock(text):
    hours, minutes = map(int, text.split(":"))
    return 1_000_000 + 60 * (minutes + 60 * (hours + (24 if hours < 12 else 0)))


def night():
    """Yield (time, note, state, alerts) for each check, using the real decision code."""
    state = {}
    for at, down, note in NIGHT:
        lost = {node["last_known_address"] for node in NODES if node["name"] in down}
        state, alerts = fleet_poll.poll_once(
            {"nodes": NODES}, state, {}, {}, lambda address, _port: address not in lost, clock(at))
        yield at, note, state, alerts


def braid(pause):
    # Two voices. What they agree on holds. The rest is only light.
    for row in range(18):
        left, right = [(0, 8), (1, 7), (3, 5), (4, 4), (3, 5), (1, 7)][row % 6]
        line = [" "] * 9
        line[left], line[right] = ("/", "\\") if row % 6 > 3 else ("\\", "/")
        if left == right:
            line[left] = "○"
        print("        " + "".join(line))
        time.sleep(pause / 8)
    print("\n   /// signal was here.\n   Who will save us in our final hour?\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fast", action="store_true", help="no pauses")
    parser.add_argument("--sing", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    pause = 0 if args.fast else 2.4
    if args.sing:
        braid(pause)
        return 0
    print("\nA pretend fleet, one night. Nothing here touches your network.\n")
    checks = sent = 0
    for at, note, state, alerts in night():
        checks += 1
        lights = "  ".join(f"{'🟢' if entry['up'] else '🔴'} {name}" for name, entry in state.items())
        print(f"{at}  {lights}\n       {note}")
        for kind, name, node, _text in alerts:
            sent += 1
            style = ntfy.STYLES[kind]
            print(f"       📱 {style.emoji} {style.label} · {name} ({node['role']})")
        print(flush=True)
        time.sleep(pause)
    print(f"{checks} checks, {sent} phone alerts. You only hear about changes.")
    print("Next: put your own machines in. See README.md, 'Set it up for real'.\n")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
