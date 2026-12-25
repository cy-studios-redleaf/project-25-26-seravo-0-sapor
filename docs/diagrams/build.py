#!/usr/bin/env python3
"""Draw the project's device diagrams as SVG files. Standard library only.

Run from any folder: python3 docs/diagrams/build.py
Input: the DIAGRAMS table below. Output: one .svg per entry, beside this file.
"""
from html import escape
import json
from math import atan2, degrees, hypot
from pathlib import Path

LOGOS = json.loads((Path(__file__).resolve().parent / "logos.json").read_text())   # shapes from Simple Icons (CC0)
INK, BODY, FACE, SCREEN, GLOW, WARM = "#22324a", "#c9d5e4", "#eef3f9", "#17324f", "#58d6c0", "#f2a541"


def r(x, y, w, h, fill=BODY, rx=4, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="2" {extra}/>'


def c(x, y, rad, fill=FACE, sw=2):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>'


def p(d, fill="none", stroke=INK, sw=2):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def dot(x, y, fill=GLOW, rad=2.2):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}"/>'


def logo(name, x, y, size, fill):
    """A maker's or system's mark, centred on x, y."""
    return f'<path d="{LOGOS[name]}" fill="{fill}" transform="translate({x - size / 2},{y - size / 2}) scale({size / 24})"/>'


def small(x, y, text, size=6.5, fill="#dfe7f0", weight=700):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="middle" letter-spacing=".3">{text}</text>'


SHELL, DECK, EDGE = "#3a4049", "#5a626d", "#14181f"


def laptop(screen, dx=0, dy=0, maker="dell", wall="#17324f"):
    """A business laptop: thin bezel, webcam, maker's badge on the chin, keyboard deck."""
    return (f'<g transform="translate({dx},{dy})"><rect x="-38" y="-38" width="76" height="54" rx="4" fill="{SHELL}" stroke="{EDGE}" stroke-width="1.6"/>'
            f'<rect x="-35" y="-34" width="70" height="43" rx="1.5" fill="{wall}"/><circle cx="0" cy="-36" r=".9" fill="#9fb3c8"/>' + screen
            + (logo(maker, 0, 12.6, 5.4, "#cfd6de") if maker else "")
            + f'<path d="M-38 16 H38 L49 27 H-49 Z" fill="{DECK}" stroke="{EDGE}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M-31 18.5 H31 L34 22 H-34 Z" fill="{EDGE}" opacity=".75"/><path d="M-9 23.6 H9 L10 26 H-10 Z" fill="#747d89"/>'
            f'<path d="M-49 27 H49 Q48 31.5 43 31.5 H-43 Q-48 31.5 -49 27 Z" fill="{SHELL}" stroke="{EDGE}" stroke-width="1.6"/></g>')


def desktop(name, fill, size=19):
    """The running system's logo on a desktop with a dock."""
    return logo(name, 0, -15, size, fill) + '<rect x="-15" y="2.5" width="30" height="4" rx="2" fill="#ffffff" opacity=".28"/>' + "".join(dot(x, 4.5, k, 1.2) for x, k in ((-10, "#58d6c0"), (-5, "#f2a541"), (0, "#7cc4ff"), (5, "#e5675f"), (10, "#dfe7f0")))


def metal(x, y, w, h):
    """The dark case that Omada wired gear shares."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#2b3038" stroke="{EDGE}" stroke-width="1.6"/>'
            f'<path d="M{x + 3} {y + 1.8} H{x + w - 3}" stroke="#6b7480" stroke-width="1"/>')


def jacks(x, y, n, step=8.4):
    """Ethernet sockets with a link light above each."""
    return "".join(f'<path d="M{x + i * step} {y} h6.6 v6.4 h-1.5 v1.5 h-3.6 v-1.5 h-1.5 Z" fill="#0c0f14" stroke="#9aa5b1" stroke-width=".9"/>'
                   + dot(x + i * step + 3.3, y - 2.6, GLOW if i % 3 != 2 else "#59626e", 1.1) for i in range(n))


def fold(x=0, y=0, k=1.0):
    """A Galaxy Z Fold7, open: wide, thin, square corners, crease, camera hole on the right."""
    return (f'<g transform="translate({x},{y}) scale({k})"><path d="M-36 -36 L0 -33 L36 -36 Q38.5 -36 38.5 -33 V33 Q38.5 36 36 36 L0 33 L-36 36 Q-38.5 36 -38.5 33 V-33 Q-38.5 -36 -36 -36 Z" fill="{EDGE}" stroke="#5c6673" stroke-width="1.4"/>'
            '<path d="M-36 -33.6 L0 -30.8 V30.8 L-36 33.6 Z" fill="#eef3f9"/><path d="M0 -30.8 L36 -33.6 V33.6 L0 30.8 Z" fill="#dfe8f2"/>'
            '<path d="M0 -30.8 V30.8" stroke="#b9c6d5" stroke-width="1.6"/><circle cx="25" cy="-26.5" r="1.7" fill="#14181f"/>'
            + BELL(-18, -11, 1) + '<path d="M-29 8 H-8 M-29 14 H-13" stroke="#8aa0ba" stroke-width="2.4" stroke-linecap="round"/>'
            + "".join(f'<rect x="6" y="{yy}" width="25" height="8" rx="4" fill="{f}"/>' for yy, f in ((-14, "#58d6c0"), (-2, "#c9d5e4"), (10, "#c9d5e4")))
            + logo("android", -18, 25, 9, "#3ddc84") + "</g>")


def tablet(x=0, y=0, k=1.0):
    """A Galaxy Tab S9 Ultra: very wide, thin bezel, small camera notch."""
    return (f'<g transform="translate({x},{y}) scale({k})"><rect x="-46" y="-29" width="92" height="58" rx="4" fill="{EDGE}" stroke="#5c6673" stroke-width="1.4"/>'
            '<rect x="-43" y="-26" width="86" height="52" rx="2" fill="#17324f"/><path d="M-6 -26 H6 L4.5 -23.6 H-4.5 Z" fill="#14181f"/>'
            '<rect x="-37" y="-18" width="34" height="9" rx="2" fill="#2c5277"/><rect x="-37" y="-5" width="34" height="9" rx="2" fill="#2c5277"/>'
            + logo("android", 22, -8, 15, "#3ddc84") + "</g>")


def wifi(x, y, s=1.0, col=INK):
    return "".join(p(f"M{x-k*s} {y-k*.55*s} Q{x} {y-k*1.35*s} {x+k*s} {y-k*.55*s}", stroke=col, sw=2.4) for k in (6, 12, 18)) + dot(x, y, col, 2.6)


def ports(x, y, n, step=11):
    return "".join(r(x + i * step, y, 8, 8, SCREEN, 1) + dot(x + i * step + 4, y - 4, GLOW, 1.6) for i in range(n))


MODEL = "".join(p(d, stroke=GLOW, sw=1.4) for d in ("M9 -25 L19 -15 L29 -25", "M9 -5 L19 -15 L29 -5", "M9 -25 V-5", "M29 -25 V-5")) \
    + "".join(dot(x, y, GLOW, 2.6) for x, y in ((9, -25), (29, -25), (19, -15), (9, -5), (29, -5)))
POP = desktop("popos", "#48b9c7")
TUX = desktop("linux", "#f4f7fb")
WIN = desktop("windows11", "#4cc2ff")
BRAIN = logo("popos", -15, -15, 19, "#48b9c7") + MODEL
BELL = lambda x, y, s=1: f'<g transform="translate({x},{y}) scale({s})">' + p("M-9 6 C-6 2 -7 -9 0 -10 C7 -9 6 2 9 6 Z", WARM) + p("M-3 9 Q0 13 3 9") + "</g>"
TICK = lambda x, y: p(f"M{x-6} {y} L{x-1} {y+5} L{x+8} {y-6}", stroke=GLOW, sw=3.4)

CAR = ('<path d="M-49 14 Q-50 2 -40 -1 L-27 -4 Q-15 -19 2 -19 Q17 -19 27 -5 Q44 -3 48 4 Q50 9 48 15 Q47 17 44 17 H-45 Q-48 17 -49 14 Z" fill="#d6453d" stroke="#14181f" stroke-width="1.8" stroke-linejoin="round"/>'
       '<path d="M-21 -4 Q-12 -15 -1 -15.4 V-4 Z M3 -15.4 Q14 -15 22 -4 H3 Z" fill="#bfe0f7" stroke="#14181f" stroke-width="1.3" stroke-linejoin="round"/>'
       '<path d="M1 -3 V15 M-43 5 H44" stroke="#9c2c26" stroke-width="1.1"/><path d="M5 0 H11 M-19 0 H-13" stroke="#14181f" stroke-width="1.8" stroke-linecap="round"/>'
       '<path d="M42 -1.5 Q47 0 47.5 4 H42 Z" fill="#fff3c4" stroke="#14181f" stroke-width="1"/><path d="M-48.6 4 H-43 V9 H-49 Z" fill="#ff8a7a" stroke="#14181f" stroke-width="1"/>'
       + "".join(f'<circle cx="{x}" cy="17" r="10.5" fill="#1d2229" stroke="#14181f"/><circle cx="{x}" cy="17" r="6" fill="#c3ccd6"/><circle cx="{x}" cy="17" r="1.8" fill="#1d2229"/>'
                 + "".join(f'<path d="M{x} 17 l{a} {b}" stroke="#5c6673" stroke-width="1.3"/>' for a, b in ((0, -5.5), (5.2, -1.7), (3.2, 4.4), (-3.2, 4.4), (-5.2, -1.7))) for x in (-29, 29)))

ICONS = {
    "orchestrator": laptop(BRAIN), "linux": laptop(POP), "windows": laptop(WIN, maker=None, wall="#0b3a6b"),
    "anylinux": laptop(TUX, maker=None), "anylaptops": laptop("", -9, -8, None) + laptop(TUX, 9, 6, None),
    "laptops": laptop("", -9, -8) + laptop(POP, 9, 6),
    "phone": fold(),
    "mobiles": tablet(-6, -8, .98) + fold(27, 12, .6),
    "router": metal(-48, -4, 96, 25) + small(-31, 8, "omada") + logo("tplink", -31, 14.5, 6, "#4acbd6") + jacks(-12, 6, 6, 9) + dot(44, 1.5, GLOW, 1.3) + metal(-26, -30, 52, 20) + small(-9, -18, "omada") + jacks(7, -21, 2),
    "switch": metal(-50, -14, 100, 28) + small(-34, -2, "omada") + logo("tplink", -34, 6, 6, "#4acbd6") + jacks(-19, -3, 6, 8.2) + "".join(f'<rect x="{x}" y="-3" width="7.5" height="7" rx="1" fill="#0c0f14" stroke="#c7a24a" stroke-width="1"/>' for x in (32, 41)) + p("M-40 14 V18 M40 14 V18", stroke=EDGE, sw=5),
    "controller": metal(-36, -16, 72, 34) + small(-13, -1, "omada", 9) + logo("tplink", -13, 8.5, 8, "#4acbd6") + jacks(13, 1, 2, 9.5) + "".join(dot(x, -9.5, k, 1.3) for x, k in ((14, GLOW), (20, GLOW), (26, "#59626e"))) + p("M-26 18 V22 M26 18 V22", stroke=EDGE, sw=4),
    "ap": '<ellipse cx="0" cy="15" rx="45" ry="15" fill="#c3ccd6" stroke="#7d8996" stroke-width="1.4"/><ellipse cx="0" cy="11" rx="45" ry="15" fill="#ffffff" stroke="#7d8996" stroke-width="1.4"/><ellipse cx="0" cy="9.5" rx="33" ry="9.5" fill="#f5f7fa" stroke="#dbe2ea" stroke-width="1.2"/>' + small(0, 12.5, "omada", 8.5, "#59626e") + dot(0, 19.8, "#35c46a", 1.7) + wifi(0, -12),
    "travel": p("M-24 0 V-34 M24 0 V-34", sw=4) + r(-34, -4, 68, 28, BODY, 6) + dot(-22, 10) + dot(-13, 10, WARM) + p("M2 10 H24", sw=3),
    "hotspot": r(-20, -26, 40, 56, BODY, 8) + r(-13, -18, 26, 18, SCREEN, 2) + "".join(p(f"M{-9+i*6} -3 V{-6-i*3}", stroke=GLOW, sw=3) for i in range(4)) + c(0, 15, 6),
    "dish": '<path d="M2 4 V26 M2 25 L-20 33 M2 25 L24 33 M2 25 L-6 34 M2 25 L10 34" stroke="#7d8996" stroke-width="4" stroke-linecap="round" fill="none"/><path d="M2 4 V25" stroke="#e8edf3" stroke-width="2"/><path d="M-40 -10 L18 -34 L40 -8 L-18 18 Z" fill="#ffffff" stroke="#7d8996" stroke-width="1.6" stroke-linejoin="round"/><path d="M-40 -10 L-18 18 L-18 22 L-40 -6 Z" fill="#c3ccd6" stroke="#7d8996" stroke-width="1.2"/><path d="M-18 18 L40 -8 V-4 L-18 22 Z" fill="#aab5c1" stroke="#7d8996" stroke-width="1.2"/>',
    "mic": r(-13, -38, 26, 46, BODY, 13) + p("M-6 -27 H6 M-6 -19 H6 M-6 -11 H6") + p("M-22 -8 Q-22 18 0 18 Q22 18 22 -8 M0 18 V31 M-13 32 H13", sw=3),
    "drive": r(-30, -36, 60, 72, BODY, 6) + c(0, -8, 22, FACE) + c(0, -8, 6, BODY) + p("M20 24 L3 -5", sw=4) + dot(-20, 27),
    "books": r(-36, -28, 16, 58, "#7aa7d9", 2) + r(-20, -34, 16, 64, WARM, 2) + r(-4, -24, 14, 54, GLOW, 2) + p("M14 -22 L28 -26 L42 26 L28 30 Z", BODY) + p("M-48 31 H48", sw=3),
    "gpu": r(-44, -24, 88, 42, BODY, 4) + c(-18, -3, 14, FACE) + c(18, -3, 14, FACE) + "".join(p(f"M{x} -3 L{x+a} {-3+b}") for x in (-18, 18) for a, b in ((0, -11), (10, 6), (-10, 6))) + r(-30, 18, 46, 8, WARM, 1),
    "camera": r(-34, -18, 52, 28, FACE, 9) + c(-20, -4, 9, SCREEN) + dot(-20, -4, GLOW, 3) + p("M4 10 L14 28 H30 M30 18 V36", sw=4) + p("M18 -10 L30 -4 L18 2", BODY),
    "smart": p("M-33 2 C-33 -6 -42 -8 -42 -19 A16 16 0 0 1 -10 -19 C-10 -8 -19 -6 -19 2 Z", WARM) + r(-36, 3, 20, 9, BODY, 2) + r(2, -26, 42, 28, INK, 3) + r(6, -22, 34, 20, "#7cc4ff", 1) + p("M23 2 V9 M12 10 H34") + c(-4, 24, 11, FACE) + p("M-4 24 L1 18"),
    "home": p("M-40 0 L0 -34 L40 0", sw=4) + p("M-30 -6 V30 H30 V-6 L0 -31 Z", FACE) + r(-8, 8, 16, 22, WARM, 1) + wifi(0, 0, .7, "#2f6db5"),
    "cloud": p("M-28 18 C-52 18 -50 -10 -28 -10 C-26 -34 10 -38 16 -16 C40 -22 50 16 28 18 Z", FACE),
    "browser": r(-42, -32, 84, 62, FACE, 5) + r(-42, -32, 84, 14, BODY, 5) + "".join(dot(x, -25, k, 2.6) for x, k in ((-34, "#e5675f"), (-26, WARM), (-18, GLOW))) + r(-34, -11, 68, 10, "#dcebfb", 2) + r(-34, 4, 68, 10, "#dcebfb", 2) + p("M-29 -6 H8 M-29 9 H18", stroke="#6d86a3"),
    "server": r(-36, -34, 72, 20, BODY, 4) + r(-36, -11, 72, 20, BODY, 4) + r(-36, 12, 72, 20, BODY, 4) + "".join(dot(-26, y, k, 3) + p(f"M-8 {y} H26", stroke="#6d86a3", sw=3) for y, k in ((-24, GLOW), (-1, GLOW), (22, WARM))),
    "shield": p("M0 -36 L30 -25 V-2 C30 18 12 30 0 36 C-12 30 -30 18 -30 -2 V-25 Z", BODY) + r(-17, -14, 34, 8, INK, 3) + r(-17, 0, 24, 8, INK, 3),
    "queue": "".join(r(-32 + i * 5, -30 + i * 14, 56, 26, FACE, 4) for i in range(3)) + p("M-14 9 H22 M-14 16 H12", stroke="#6d86a3") ,
    "done": r(-28, -36, 56, 70, FACE, 4) + r(-12, -41, 24, 10, BODY, 3) + TICK(-12, -12) + TICK(-12, 10) + p("M4 -12 H18 M4 10 H18", stroke="#6d86a3"),
    "alert": BELL(0, 0, 3),
    "sheet": r(-38, -34, 76, 68, FACE, 5) + r(-38, -34, 76, 15, "#2f9e6e", 5) + p("M-38 -4 H38 M-38 12 H38 M-14 -19 V34 M13 -19 V34", stroke="#8aa0ba") + r(-11, -2, 21, 12, GLOW, 1),
    "editor": r(-44, -34, 88, 62, SCREEN, 5) + r(-44, -34, 14, 62, "#2f6db5", 5) + p("M-22 -20 H4 M-16 -10 H-2 M-16 0 H8 M-22 10 H0", stroke=GLOW, sw=3) + r(16, -26, 22, 46, BODY, 3) + p("M21 -18 H33 M21 -10 H30", stroke="#6d86a3"),
    "keys": r(-44, -18, 48, 38, FACE, 7) + r(10, -18, 34, 38, FACE, 7) + f'<text x="-20" y="6" font-size="15" font-weight="700" fill="{INK}" text-anchor="middle">Ctrl</text><text x="27" y="7" font-size="18" font-weight="700" fill="{INK}" text-anchor="middle">S</text>',
    "person": c(0, -20, 14, WARM) + p("M-28 32 C-28 4 28 4 28 32 Z", "#7aa7d9"),
    "watch": r(-11, -38, 22, 76, BODY, 5) + r(-18, -20, 36, 40, INK, 9) + r(-13, -15, 26, 30, SCREEN, 5) + p("M0 -7 V1 L7 5", stroke=GLOW, sw=2.6),
    "minipc": r(-30, -22, 60, 46, BODY, 5) + p("M-20 -10 H8 M-20 -3 H8 M-20 4 H8", stroke="#6d86a3") + c(20, -8, 5, FACE) + r(-20, 11, 10, 6, SCREEN, 1) + r(-6, 11, 10, 6, SCREEN, 1) + dot(20, 14),
    "gear": "".join(f'<rect x="-6" y="-36" width="12" height="16" rx="2" fill="{BODY}" stroke="{INK}" stroke-width="2" transform="rotate({a})"/>' for a in range(0, 360, 45)) + c(0, 0, 26, BODY) + c(0, 0, 10, FACE),
    "weather": p("M0 34 V-14", sw=4) + p("M-30 -22 L0 -14 L30 -22", sw=3) + c(-32, -22, 7, WARM) + c(32, -22, 7, WARM) + c(0, -20, 6, GLOW) + r(-12, 6, 24, 14, FACE, 2),
    "solar": p("M-34 14 L-22 -26 H38 L26 14 Z", SCREEN) + p("M-14 14 L-2 -26 M6 14 L18 -26 M-28 -6 H32", stroke="#7cc4ff") + p("M-4 14 V30 M-18 31 H12", sw=3),
    "mower": CAR,
}

LINKS = {   # line style: (colour, words for the key)
    "wired": ("#2f6db5", "Network cable"), "wifi": ("#0f9d8a", "Wi-Fi"), "mesh": ("#7a4fc0", "Encrypted mesh link"),
    "flow": ("#4a6585", "Information"), "dash": ("#8a97a8", "Backup or planned"),
}


def wrap(text, x, y, size, weight, fill):
    return "".join(f'<text x="{x}" y="{y + i * (size + 3)}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="middle">{escape(t)}</text>'
                   for i, t in enumerate(text.split("|")))


def route(a, b, low_a, low_b, words):
    """Square route between two devices, leaving from the side that faces the other one."""
    (x1, y1), (x2, y2) = a, b
    dx, dy = x2 - x1, y2 - y1
    sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
    side = 64
    a_v, b_v = y1 + (low_a if sy > 0 else -50), y2 + (-50 if sy > 0 else low_b)
    mid = next((float(w[2:]) for w in words if w.startswith("m=")), None)
    if abs(dy) < 8:
        return [(x1 + sx * side, y1), (x2 - sx * side, y1)]
    if abs(dx) < 8:
        return [(x1, a_v), (x1, b_v)]
    if "hv" in words:
        return [(x1 + sx * side, y1), (x2, y1), (x2, b_v)]
    if "vh" in words:
        return [(x1, a_v), (x1, y2), (x2 - sx * side, y2)]
    if "vhv" in words:
        m = mid if mid is not None else (a_v + b_v) / 2
        return [(x1, a_v), (x1, m), (x2, m), (x2, b_v)]
    m = mid if mid is not None else (x1 + x2) / 2
    return [(x1 + sx * side, y1), (m, y1), (m, y2), (x2 - sx * side, y2)]


def rounded(pts, rad=14):
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (ax, ay), (bx, by), (cx, cy) in zip(pts, pts[1:], pts[2:]):
        la, lc = hypot(ax - bx, ay - by), hypot(cx - bx, cy - by)
        k = min(rad, la / 2, lc / 2)
        d += f" L{bx + (ax - bx) / la * k:.1f} {by + (ay - by) / la * k:.1f} Q{bx:.1f} {by:.1f} {bx + (cx - bx) / lc * k:.1f} {by + (cy - by) / lc * k:.1f}"
    return d + f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f}"


def plug(x, y, angle):
    """A network plug whose cable leaves towards +x before rotation."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle:.0f})"><rect x="-9" y="-6" width="14" height="12" rx="2" fill="#dbe7f5" stroke="{INK}" stroke-width="1.6"/>'
            f'<path d="M-9 -3 H-4 M-9 0 H-4 M-9 3 H-4" stroke="{WARM}" stroke-width="1.5"/><rect x="5" y="-4" width="6" height="8" rx="1.5" fill="#2f6db5" stroke="{INK}" stroke-width="1.4"/></g>')


def heading(a, b):
    return degrees(atan2(b[1] - a[1], b[0] - a[0]))


def longest(pts):
    k = max(range(len(pts) - 1), key=lambda i: hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]))
    return (pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2


def link(kind, pts, both):
    colour = LINKS[kind][0]
    if kind == "wired":
        d = rounded(pts)
        return "".join(f'<path d="{d}" fill="none" stroke="{k}" stroke-width="{w}" stroke-linecap="round"{c}/>' for k, w, c in ((INK, 8, ""), (colour, 5, ""), ("#bfe0ff", 1.8, ' class="data"'))) \
            + plug(*pts[0], heading(pts[0], pts[1])) + plug(*pts[-1], heading(pts[-1], pts[-2]))
    if kind == "wifi":
        (x1, y1), (x2, y2) = pts[0], pts[-1]
        dist, ang = hypot(x2 - x1, y2 - y1), heading(pts[0], pts[-1])
        n = max(3, int(dist // 13))
        waves = "".join(f'<path d="M{i * dist / n:.1f} {-h:.1f} Q{i * dist / n + h * .9:.1f} 0 {i * dist / n:.1f} {h:.1f}" opacity="{o:.2f}" class="wave" style="animation-delay:{i * .12:.2f}s"/>'
                        for i in range(n + 1) for h, o in [(5 + 6 * i / n, 1 - .5 * i / n)])
        return f'<g transform="translate({x1:.1f},{y1:.1f}) rotate({ang:.1f})" fill="none" stroke="{colour}" stroke-width="2.8" stroke-linecap="round">{waves}</g>'
    dash = ' stroke-dasharray="3 7" stroke-linecap="round"' if kind == "dash" else ""
    start = f' marker-start="url(#{kind})"' if both else ""
    out = f'<path d="{rounded(pts)}" fill="none" stroke="{colour}" stroke-width="{3.4 if kind == "mesh" else 2.6}"{dash}{start} marker-end="url(#{kind})"/>'
    if kind == "mesh":
        (ax, ay), (bx, by) = pts[0], pts[1]
        k = min(.5, 90 / hypot(bx - ax, by - ay))
        x, y = ax + (bx - ax) * k, ay + (by - ay) * k
        out += (f'<g transform="translate({x:.0f},{y:.0f})"><circle r="13" fill="#fff" stroke="{colour}" stroke-width="2.4"/><path d="M-4 -1 V-4 A4 4 0 0 1 4 -4 V-1" fill="none" stroke="{colour}" stroke-width="2"/>'
                f'<rect x="-6" y="-1" width="12" height="8" rx="1.5" fill="{colour}"/></g>')
    return out


def draw(spec):
    nodes, width = spec["nodes"], spec["w"]
    kinds, links, labels = [], [], []

    def low(n):
        _, _, _, label, sub = nodes[n]
        return 60 + 18 * len(label.split("|")) + (16 * len(sub.split("|")) if sub else 0)

    for line in spec["lines"]:
        a, b, text = line[:3]
        words = line[3].split() if len(line) > 3 else []
        kind = next((w for w in words if w in LINKS), "flow")
        if kind not in kinds:
            kinds.append(kind)
        pts = route(nodes[a][1:3], nodes[b][1:3], low(a), low(b), words)
        if kind == "wifi":   # radio goes straight, not round corners
            lean = 26 * ((pts[-1][0] > pts[0][0]) - (pts[-1][0] < pts[0][0])) if "vhv" in words else 0
            pts = [(pts[0][0] + lean, pts[0][1]), pts[-1]]
        links.append((kind == "wired", link(kind, pts, "both" in words)))
        if text:
            mx, my = longest(pts)
            my -= 22 if kind == "mesh" else 0
            rows = text.split("|")
            tw = max(len(t) for t in rows) * 7.0 + 16
            labels.append(f'<rect x="{mx - tw / 2:.0f}" y="{my - 9 * len(rows) - 2:.0f}" width="{tw:.0f}" height="{18 * len(rows) + 4}" rx="{11 if len(rows) == 1 else 7}" fill="#fff" stroke="{LINKS[kind][0]}" stroke-width="1.2"/>'
                          + "".join(f'<text x="{mx:.0f}" y="{my - 9 * len(rows) + 13.5 + 18 * i:.1f}" font-size="13" fill="#22324a" text-anchor="middle">{escape(t)}</text>' for i, t in enumerate(rows)))
    show_key = bool(set(kinds) - {"flow"})
    height = spec["h"] + (46 if show_key else 0)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" '
           f'font-family="Segoe UI, Helvetica, Arial, sans-serif"><title>{escape(spec["title"])}</title><defs>'
           '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#f1f5fa"/></linearGradient>'
           '<filter id="s" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#22324a" flood-opacity=".22"/></filter>'
           + "".join(f'<marker id="{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="{5.4 if k == "mesh" else 6.6}" markerHeight="{5.4 if k == "mesh" else 6.6}" orient="auto-start-reverse"><path d="M0 .6 L9.4 5 L0 9.4 L2.4 5 Z" fill="{v[0]}"/></marker>' for k, v in LINKS.items())
           + '</defs><style>.data{stroke-dasharray:10 8;animation:d 1.6s linear infinite}.wave{animation:w 1.8s ease-in-out infinite}'
           '@keyframes d{to{stroke-dashoffset:-36}}@keyframes w{0%,100%{stroke-opacity:1}50%{stroke-opacity:.35}}'
           '@media (prefers-reduced-motion:reduce){.data,.wave{animation:none}}</style>'
           + f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="18" fill="url(#bg)" stroke="#d5dfeb"/>']
    for x, y, w, h, name, tint in spec.get("groups", []):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{tint}" stroke="#c3d0df"/>'
                   f'<text x="{x + 16}" y="{y + 26}" font-size="16" font-weight="700" fill="#3b5b80">{escape(name)}</text>')
    out += [svg for _, svg in sorted(links, key=lambda k: k[0])]
    for icon, x, y, label, sub in nodes.values():
        out.append(f'<g transform="translate({x},{y})" filter="url(#s)">{ICONS[icon]}</g>' + wrap(label, x, y + 58, 15, 700, "#14233a"))
        if sub:
            out.append(wrap(sub, x, y + 58 + 18 * len(label.split("|")), 13, 400, "#4c627d"))
    out += labels
    if show_key:
        x, y = 34, height - 24
        for k in [k for k in LINKS if k in kinds]:
            out.append(link(k, [(x, y), (x + 62, y)], False) + f'<text x="{x + 78}" y="{y + 5}" font-size="13" fill="#4c627d">{LINKS[k][1]}</text>')
            x += 78 + len(LINKS[k][1]) * 7 + 34
    out.append(f'<text x="{width - 20}" y="{height - 16}" font-size="11" fill="#a9b8ca" text-anchor="end">○ ///</text>')  # signal was here
    return "\n".join(out + ["</svg>"]) + "\n"


BLUE, GREEN, SAND = "#eaf2fc", "#eaf8f4", "#fdf5e8"
DIAGRAMS = {
    "fleet-today": dict(title="The fleet and how it is connected", w=1160, h=520,
        groups=[(20, 20, 1120, 205, "Network", GREEN), (20, 280, 540, 220, "On cable", BLUE), (600, 280, 540, 220, "On Wi-Fi", SAND)],
        nodes={"dish": ("dish", 125, 110, "Satellite internet", ""), "net": ("router", 370, 110, "Router and controller", ""), "sw": ("switch", 620, 110, "Switch", ""), "ap": ("ap", 870, 110, "Access points", ""),
               "or": ("orchestrator", 205, 380, "AI orchestrator", "runs Seravo-0,|monitors and archive"), "hub": ("windows", 440, 380, "Windows hub", "runs Seravo-0/2 and|the voice service"),
               "lap": ("laptops", 700, 380, "Linux laptops", "health reports; one|carries the microphone"), "mob": ("mobiles", 870, 380, "Phone and tablet", "alerts and decisions"), "iot": ("smart", 1045, 380, "Smart devices", "kept on their|own segment")},
        lines=[("dish", "net", "", "wired"), ("net", "sw", "", "wired"), ("sw", "ap", "", "wired"), ("sw", "or", "", "wired vhv m=252"), ("sw", "hub", "", "wired vhv m=252"), ("ap", "lap", "", "wifi vhv"), ("ap", "mob", "", "wifi"), ("ap", "iot", "", "wifi vhv")]),
    "notification-stream": dict(title="How a notification reaches the phone and the public page", w=1100, h=470,
        nodes={"src": ("laptops", 100, 215, "Laptops, network|and jobs", ""), "orch": ("orchestrator", 310, 215, "Monitors", "on the orchestrator"), "srv": ("server", 530, 215, "Private|notification server", ""),
               "phone": ("phone", 770, 75, "Phone and tablet", "full message"), "hist": ("drive", 1000, 215, "History", "90 days, longer if major"), "mask": ("shield", 770, 345, "Masking and check", "names become roles"), "web": ("browser", 1000, 345, "Public page", "at most hourly")},
        lines=[("src", "orch", ""), ("orch", "srv", ""), ("srv", "phone", ""), ("srv", "hist", ""), ("srv", "mask", ""), ("mask", "web", "if clean")]),
    "jenny-turn": dict(title="One question to Jenny", w=1160, h=620,
        nodes={"you": ("person", 90, 110, "You", ""), "mic": ("linux", 330, 110, "Laptop with a microphone", "waits for the wake phrase"), "hub": ("windows", 620, 110, "Windows hub", "speech to text"), "say": ("mic", 900, 110, "Jenny speaks", "Piper voice"),
               "live": ("controller", 330, 430, "Live check", "fixed list, looks only"), "gpu": ("gpu", 620, 430, "Seravo-0/2", "writes the answer"), "know": ("books", 900, 430, "Fleet notes", "reviewed pages")},
        lines=[("you", "mic", "1. ask"), ("mic", "hub", "2. sound"), ("hub", "say", "3. confirm + time"), ("hub", "live", "4a. known question", "both vhv"), ("hub", "gpu", "4b. anything else", "both"), ("gpu", "know", "looks up", "both")]),
    "which-one": dict(title="When several units fit the question", w=1160, h=240,
        nodes={"q": ("person", 90, 110, "You", "What firmware is on|my access point?"), "c": ("controller", 340, 110, "Live records", "four units found"), "j": ("mic", 600, 110, "Jenny", "lists them and asks|Which one?"), "y": ("person", 850, 110, "You", "The second one"), "a": ("ap", 1070, 110, "One exact answer", "model, serial,|firmware")},
        lines=[("q", "c", ""), ("c", "j", ""), ("j", "y", "listens again"), ("y", "a", "")]),
    "reconnect": dict(title="Reconnecting a device by voice", w=1160, h=420,
        nodes={"y": ("person", 90, 190, "You", "Reconnect the TV"), "j": ("mic", 345, 190, "Jenny", "finds it, then asks|Shall I go ahead?"), "o": ("orchestrator", 625, 190, "Orchestrator", "checks what is allowed"), "c": ("controller", 900, 80, "Network controller", "drops its Wi-Fi link"), "h": ("home", 900, 300, "Home Assistant", "reloads its link"), "t": ("smart", 1085, 190, "The device", "joins again")},
        lines=[("y", "j", "", "both"), ("j", "o", "only after yes"), ("o", "c", ""), ("o", "h", ""), ("c", "t", "", "hv"), ("h", "t", "", "hv")]),
    "lights": dict(title="Turning on a light by voice", w=1160, h=240,
        nodes={"y": ("person", 90, 110, "You", "Dim the kitchen light|to 30 percent"), "j": ("mic", 345, 110, "Jenny", "matches every word|to a light"), "o": ("orchestrator", 600, 110, "Orchestrator", "lights only,|with a limit"), "h": ("home", 850, 110, "Home Assistant", "sets the light"), "t": ("smart", 1070, 110, "The light", "read back|to be sure")},
        lines=[("y", "j", "", "both"), ("j", "o", ""), ("o", "h", ""), ("h", "t", "", "both")]),
    "alert-to-decision": dict(title="From an alert to a decision", w=1100, h=520,
        nodes={"a": ("alert", 90, 110, "Alert", ""), "q": ("queue", 300, 110, "Review queue", "repeats join one item"), "p": ("phone", 530, 110, "Phone", "three buttons"),
               "ai": ("windows", 790, 110, "Local model checks", "looks only, repairs nothing"), "log": ("done", 1010, 110, "Settled", "logged for spot checks"),
               "wait": ("queue", 390, 365, "Waiting list", "kept for later"), "close": ("drive", 670, 365, "Closed", "record kept"), "page": ("browser", 960, 365, "Review page", "approve, deny or dismiss")},
        lines=[("a", "q", ""), ("q", "p", ""), ("p", "ai", "agent"), ("ai", "log", ""), ("p", "wait", "later", "vhv"), ("p", "close", "not relevant", "vhv"), ("ai", "page", "needs a person", "vhv")]),
    "spoken-question": dict(title="A spoken question", w=1100, h=510,
        nodes={"who": ("person", 90, 100, "You", ""), "mic": ("mic", 290, 100, "Voice device", "waits for the wake word"), "hub": ("windows", 540, 100, "Windows hub", "turns speech into text"),
               "know": ("books", 540, 400, "Fleet notes", "on the orchestrator"), "gpu": ("gpu", 1000, 100, "Local model", "writes the answer"), "bak": ("orchestrator", 1000, 400, "Backup model", "general questions only")},
        lines=[("who", "mic", "1. ask", "both"), ("mic", "hub", "2. speech"), ("hub", "know", "3. look up", "both"), ("hub", "gpu", "4. question and notes", "both"), ("gpu", "bak", "if the main|model is down", "dash")]),
    "target-picture": dict(title="The long-term design", w=1100, h=690,
        groups=[(20, 20, 240, 650, "In the field", SAND), (285, 20, 520, 420, "Home network", GREEN), (285, 460, 520, 210, "Planned machines", "#f3f3f6"), (830, 20, 250, 650, "Seravo-0 core", BLUE)],
        nodes={"ph": ("mobiles", 140, 110, "Approvers", "phone and tablet"), "tr": ("travel", 140, 300, "Portable router", "brings a remote network in"), "med": ("linux", 140, 520, "Mobile laptop", "reports from anywhere"),
               "dish": ("dish", 385, 110, "Satellite internet", ""), "gw": ("router", 560, 110, "Router and controller", ""), "ap": ("ap", 725, 300, "Access points", ""), "iot": ("camera", 545, 300, "Smart devices", "isolated segment"), "hs": ("hotspot", 370, 300, "Cellular backup", "planned"),
               "enf": ("minipc", 385, 545, "Edge enforcer", "firewall and filtering"), "aud": ("minipc", 545, 545, "Internal auditor", "weekly log review"), "cre": ("server", 705, 545, "Creative and failover", "second model"),
               "br": ("orchestrator", 955, 110, "AI orchestrator", ""), "v": ("drive", 955, 320, "Archive", "long-term record"), "hub": ("windows", 955, 545, "Windows hub", "voice and local model")},
        lines=[("dish", "gw", "", "wired"), ("hs", "gw", "", "dash vhv"), ("gw", "ap", "", "wired hv"), ("ap", "iot", "", "wifi"), ("gw", "br", "", "wired"), ("br", "v", ""), ("v", "hub", "reviewed notes"), ("tr", "med", "", "wifi")]),
    "mesh": dict(title="At home and away over the encrypted mesh", w=1100, h=560,
        groups=[(20, 20, 520, 520, "At home", GREEN), (720, 20, 360, 520, "Away", SAND)],
        nodes={"or": ("orchestrator", 430, 110, "AI orchestrator", "shares the home network"), "gw": ("router", 270, 260, "Router and switch", ""), "ap": ("ap", 270, 420, "Access points", ""), "win": ("windows", 110, 110, "Windows hub", ""), "lap": ("laptops", 110, 420, "Laptops", ""), "iot": ("smart", 445, 420, "Smart devices", "cannot join the mesh"),
               "ph": ("mobiles", 890, 110, "Phone and tablet", ""), "ro": ("linux", 890, 270, "Roaming laptop", ""), "tr": ("travel", 890, 425, "Portable router", "")},
        lines=[("win", "gw", "", "wired vh"), ("or", "gw", "", "wired vh"), ("gw", "ap", "", "wired"), ("ap", "lap", "", "wifi"), ("ap", "iot", "", "wifi"), ("ph", "or", "", "mesh both m=640"), ("ro", "or", "", "mesh both m=640"), ("tr", "or", "", "mesh both m=640")]),
    "access-tiers": dict(title="Access tiers, from most to least", w=1000, h=190,
        nodes={"1": ("orchestrator", 125, 75, "1. Unrestricted admin", "orchestrator and console"), "2": ("mobiles", 375, 75, "2. Mobile admin", "phone and tablet"), "3": ("travel", 625, 75, "3. Portable bridge", "portable router"), "4": ("watch", 875, 75, "4. Watch only", "smartwatch")},
        lines=[("1", "2", ""), ("2", "3", ""), ("3", "4", "")]),
    "software-stack": dict(title="What runs on which machine", w=1100, h=440,
        groups=[(20, 20, 500, 220, "Orchestrator: Pop!_OS Linux", BLUE), (550, 20, 250, 220, "Windows hub", BLUE), (830, 20, 250, 220, "Linux laptops", GREEN)],
        nodes={"or": ("orchestrator", 110, 115, "Ollama", "local models"), "t": ("gear", 270, 115, "Python jobs", "run by systemd timers"), "n": ("server", 430, 115, "ntfy, Docker", "alerts, chat page, Git"),
               "w": ("windows", 675, 115, "Voice service", "and Ollama"), "l": ("laptops", 955, 115, "Health pulse", "Home Assistant on two"),
               "o": ("controller", 270, 345, "TP-Link Omada", "network controller"), "p": ("mobiles", 640, 345, "ntfy app", "phone and tablet")},
        lines=[("t", "n", ""), ("o", "t", "read by API"), ("n", "p", "alerts", "vh"), ("l", "p", "alerts, through ntfy", "vh")]),
    "model-sharing": dict(title="Which local model answers", w=1000, h=420,
        nodes={"q": ("mic", 100, 95, "Spoken question", ""), "j": ("gear", 100, 290, "Scheduled reviews", ""), "h": ("gpu", 460, 95, "Seravo-0/2", "Windows hub, reads fast"), "o": ("orchestrator", 460, 290, "Seravo-0", "orchestrator, longer time limit"), "b": ("orchestrator", 860, 95, "Small backup model", "on the orchestrator")},
        lines=[("q", "h", ""), ("j", "h", ""), ("j", "o", ""), ("h", "b", "if the hub model is down", "dash")]),
    "swarm": dict(title="Several machines, several models, one person deciding", w=1100, h=640,
        nodes={"j": ("queue", 100, 285, "Your questions", "short and long"), "s": ("gear", 360, 285, "swarm.py", "who finishes first?"), "g": ("gpu", 660, 85, "Graphics card machine", "long reading"), "o": ("anylinux", 660, 285, "Everyday machine", "short jobs, or backup"), "x": ("anylaptops", 660, 485, "More machines", "possible: any with a model"), "p": ("person", 980, 285, "You", "decide what to do")},
        lines=[("s", "x", "next free job", "dash"), ("x", "p", "", "dash"), ("j", "s", ""), ("s", "g", "long text"), ("s", "o", "short text"), ("g", "o", "one checks another", "dash both"), ("g", "p", "answer"), ("o", "p", "or a doubt")]),
    "command-path": dict(title="A text command from the phone", w=960, h=420,
        nodes={"p": ("phone", 90, 180, "Phone", "short text command"), "s": ("server", 320, 180, "Private|notification server", ""), "b": ("orchestrator", 570, 180, "Command bridge", "checks target, asks again"), "n": ("router", 850, 85, "Network actions", "through the controller"), "l": ("laptops", 850, 285, "Computer actions", "over the mesh")},
        lines=[("p", "s", "command", "both"), ("s", "b", "", "both"), ("b", "n", "after confirm"), ("b", "l", "after confirm")]),
    "controller-alerts": dict(title="From network data to an alert", w=1100, h=420,
        nodes={"c": ("controller", 100, 85, "Network controller", "clients, uplinks"), "m": ("laptops", 100, 280, "Mesh members", "who is online"), "d": ("orchestrator", 390, 180, "Compare with|last known state", ""), "n": ("server", 660, 180, "Private|notification server", ""), "p": ("mobiles", 930, 85, "Phone and tablet", ""), "q": ("queue", 930, 280, "Review queue", "repeats grouped")},
        lines=[("c", "d", ""), ("m", "d", ""), ("d", "n", "only if changed"), ("n", "p", ""), ("n", "q", "")]),
    "message-path": dict(title="The path of a message", w=890, h=400,
        nodes={"c": ("linux", 100, 95, "Monitor or client", "writes the message"), "s": ("server", 430, 95, "ntfy server", ""), "p": ("mobiles", 780, 95, "Phone and tablet", ""), "d": ("drive", 260, 285, "Local queue", "kept if sending fails")},
        lines=[("c", "s", "send"), ("s", "p", ""), ("c", "d", "failed", "vh"), ("d", "s", "retry", "hv")]),
    "starter-kit": dict(title="How the starter kit fits together", w=1100, h=440,
        nodes={"c": ("anylaptops", 100, 95, "Your machines", "any can also run a model"), "h": ("anylinux", 400, 95, "Hub", "fleet_poll.py"), "n": ("server", 700, 95, "ntfy", "optional"), "p": ("phone", 980, 95, "Your phone", ""), "w": ("minipc", 250, 315, "Sleeping machine", "marked for wake"), "d": ("done", 550, 315, "Daily report", "daily_status.py")},
        lines=[("c", "h", "", "both"), ("h", "n", "on change"), ("n", "p", ""), ("h", "w", "only with --apply", "dash vhv"), ("h", "d", "", "vhv"), ("d", "n", "", "hv")]),
    "future": dict(title="Planned additions around the home", w=1100, h=640,
        nodes={"w": ("weather", 100, 95, "Weather station", "planned"), "l": ("camera", 100, 285, "LiDAR and cameras", "planned, local only"), "s": ("solar", 100, 475, "Solar and utilities", "planned"),
               "h": ("home", 410, 285, "Home Assistant", "running, link planned"), "m": ("mower", 410, 495, "Mobile machines", "idea, owner approves"), "o": ("orchestrator", 720, 285, "Seravo-0 and 0/2", "running, share the work"), "v": ("mic", 720, 95, "Voice", "questions work"), "s1": ("server", 720, 495, "Seravo-1", "planned, different job"), "ms": ("laptops", 1000, 495, "More model machines", "possible, woken when needed"), "p": ("mobiles", 1000, 285, "Owner", "approves actions")},
        lines=[("w", "h", "", "dash"), ("l", "h", "", "dash"), ("s", "h", "", "dash"), ("h", "m", "", "dash"), ("h", "o", "", "dash"), ("v", "o", ""), ("s1", "o", "", "dash"), ("ms", "s1", "", "dash"), ("o", "p", "", "both")]),
    "review-page": dict(title="The private review page", w=1100, h=230,
        nodes={"a": ("alert", 90, 95, "Alert", ""), "q": ("queue", 320, 95, "Review item", "repeats added to it"), "p": ("browser", 550, 95, "Review page", "private, on the mesh"), "d": ("mobiles", 780, 95, "Listed device", "others are refused"), "s": ("done", 1000, 95, "Decision saved", "with an audit record")},
        lines=[("a", "q", ""), ("q", "p", ""), ("p", "d", "", "both"), ("d", "s", "")]),
    "healing": dict(title="Small repairs, then a person", w=1100, h=440,
        nodes={"w": ("orchestrator", 110, 200, "Watchers", "look first"), "ap": ("ap", 440, 85, "Reconnect", "weak Wi-Fi or lost gadget"), "wk": ("minipc", 440, 315, "Wake", "only if marked for wake"), "a": ("phone", 770, 200, "Alert", "what changed, what was tried"), "o": ("person", 1000, 200, "Owner decides", "")},
        lines=[("w", "ap", "limited retries"), ("w", "wk", "with a cooldown"), ("ap", "a", ""), ("wk", "a", ""), ("w", "a", "anything else"), ("a", "o", "")]),
    "polling": dict(title="How each machine is checked", w=1100, h=440,
        nodes={"h": ("orchestrator", 430, 95, "Hub", "timer, every 2 to 5 minutes"), "c": ("controller", 110, 95, "Network controller", "read-only list"), "n": ("laptops", 430, 310, "Client", "found by identity first"), "w": ("minipc", 720, 310, "Sleeping machine", "marked for wake"), "p": ("phone", 960, 95, "Phone", "one alert per change")},
        lines=[("c", "h", "clients, uplinks"), ("h", "n", "check", "both"), ("h", "p", "offline, back, or silent"), ("h", "w", "wake, if allowed", "dash vhv m=205")]),
    "repair-pipeline": dict(title="How code reaches the laptops", w=1100, h=420,
        nodes={"c": ("cloud", 110, 85, "Cloud assistants", "advice and drafts"), "f": ("gear", 110, 290, "Failed job", ""), "l": ("gpu", 360, 290, "Local code model", "small repairs only"), "t": ("done", 580, 85, "Tests and review", ""), "r": ("drive", 800, 85, "Reviewed repository", ""), "x": ("laptops", 1000, 290, "Linux laptops", "every 30 minutes")},
        lines=[("c", "t", ""), ("f", "l", "queued"), ("l", "t", "", "hv"), ("t", "r", ""), ("r", "x", "sync", "hv")]),
    "masked-feed": dict(title="Three checks before anything is public", w=1100, h=230,
        nodes={"n": ("server", 90, 95, "Private alerts", ""), "e": ("shield", 320, 95, "1. Exporter", "names become roles"), "s": ("done", 550, 95, "2. Schema check", "a failure publishes nothing"), "w": ("cloud", 780, 95, "Public snapshot", "at most hourly"), "b": ("browser", 1000, 95, "3. Your browser", "checks once more")},
        lines=[("n", "e", ""), ("e", "s", ""), ("s", "w", ""), ("w", "b", "")]),
    "private-docs": dict(title="Private notes and public pages", w=1100, h=420,
        nodes={"p": ("books", 110, 95, "Private notes", ""), "m": ("shield", 370, 95, "Mask and scan", "a leak stops it here"), "o": ("person", 630, 95, "A person reads it", ""), "w": ("browser", 900, 95, "Public page", ""), "i": ("orchestrator", 370, 300, "Local knowledge", "stays private")},
        lines=[("p", "m", ""), ("m", "o", "if clean"), ("o", "w", "approved"), ("p", "i", "", "vh")]),
    "ingest": dict(title="From a saved chat to an answer", w=1100, h=420,
        nodes={"s": ("linux", 100, 95, "Save the page", "Ctrl-S into a folder"), "a": ("drive", 350, 95, "Archive", "nothing overwritten"), "k": ("shield", 600, 95, "Screening", "personal or secret?"), "i": ("books", 840, 95, "Searchable notes", "updated hourly"), "x": ("drive", 600, 310, "Kept out", "stays private"), "m": ("gpu", 840, 310, "Local model", "information, not orders"), "u": ("mic", 1015, 310, "Your answer", "")},
        lines=[("s", "a", ""), ("a", "k", ""), ("k", "i", "no"), ("k", "x", "yes"), ("i", "m", ""), ("m", "u", "")]),
    "fleet-sync": dict(title="One reviewed copy, every laptop", w=1000, h=400,
        nodes={"r": ("drive", 110, 180, "Reviewed repository", "scripts, jobs, prompts"), "s": ("orchestrator", 420, 180, "Autosync", "every 30 minutes"), "a": ("laptops", 760, 85, "Linux laptops", ""), "f": ("linux", 760, 285, "Future laptop", "joins the same way")},
        lines=[("r", "s", ""), ("s", "a", ""), ("s", "f", "", "dash")]),
    "enrolment": dict(title="Adding a machine safely", w=1100, h=230,
        nodes={"n": ("linux", 90, 95, "New machine", ""), "k": ("shield", 320, 95, "Check its host key", "by a separate route"), "c": ("drive", 550, 95, "Copy reviewed code", "no keys or identities"), "t": ("gear", 780, 95, "Test its role", "fix or undo if it fails"), "a": ("laptops", 1000, 95, "Joins the fleet", "")},
        lines=[("n", "k", ""), ("k", "c", ""), ("c", "t", ""), ("t", "a", "")]),
    "roadmap": dict(title="The order of work", w=1000, h=200,
        nodes={"a": ("shield", 150, 80, "1. A safe core", "systems, clients, security"), "b": ("home", 500, 80, "2. Services people use", "voice, Home Assistant, reports"), "c": ("mic", 850, 80, "3. Future goals", "spoken commands, automation")},
        lines=[("a", "b", ""), ("b", "c", "")]),
    "novel": dict(title="Where the novel fits", w=1000, h=230,
        groups=[(20, 20, 420, 190, "Security mesh", BLUE), (560, 20, 420, 190, "Writing workspace (planned)", SAND)],
        nodes={"b": ("orchestrator", 230, 105, "AI orchestrator", ""), "c": ("server", 660, 105, "Creative machine", "and standby"), "n": ("books", 870, 105, "The novel", "")},
        lines=[("c", "b", "steps in if needed", "dash"), ("c", "n", "")]),
    "ai-routes": dict(title="Four ways to give your workbook to an AI assistant", w=1100, h=690,
        nodes={"w": ("sheet", 95, 300, "Your workbook", "private"), "b": ("shield", 310, 300, "Brief", "addresses left out,|you read it first"),
               "c": ("browser", 590, 85, "Web chat", "copy and paste"), "v": ("editor", 590, 245, "VS Code", "opens in its chat"), "t": ("anylinux", 590, 405, "Terminal assistant", "piped in"), "o": ("gpu", 590, 565, "Your own model", "stays at home"),
               "s": ("keys", 860, 85, "Ctrl+S", "with Tampermonkey"), "f": ("drive", 1010, 300, "Your archive", "one small file per chat")},
        lines=[("w", "b", ""), ("b", "c", "", "m=450"), ("b", "v", "", "m=450"), ("b", "t", "", "m=450"), ("b", "o", "", "m=450"), ("c", "s", ""), ("s", "f", "", "hv")]),
    "cable-first": dict(title="Wi-Fi only when the cable fails", w=1000, h=250,
        groups=[(20, 20, 465, 210, "Cable working", GREEN), (515, 20, 465, 210, "Cable lost", SAND)],
        nodes={"a": ("orchestrator", 120, 115, "Computer", "Wi-Fi off"), "b": ("switch", 385, 115, "Switch", ""), "c": ("orchestrator", 615, 115, "Computer", "Wi-Fi on"), "d": ("ap", 880, 115, "Access point", "")},
        lines=[("a", "b", "", "wired"), ("d", "c", "", "wifi")]),
}



def phone_approvals():
    """Three phone screens, drawn from the private system's real wording with invented details."""
    card, pale, soft, sky = "#142232", "#e4ecf5", "#a9bed3", "#92dcfd"
    out = []

    def say(x, y, text, size=13, fill=pale, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(text)}</text>')

    def lines(x, y, rows, step=18, **style):
        for i, row in enumerate(rows):
            say(x, y + i * step, row, **style)

    def box(x, y, w, h, fill=card, rx=12, stroke="#364b60"):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>')

    def button(x, y, w, text, fill="#aae1ff"):
        box(x, y, w, 36, fill, 8, fill)
        say(x + w / 2, y + 23, text, 13, "#092438", 600, "middle")

    def phone(x, caption, sub):
        say(x + 160, 34, caption, 17, "#14233a", 700, "middle")
        say(x + 160, 54, sub, 13, "#4c627d", 400, "middle")
        out.append(f'<rect x="{x}" y="70" width="320" height="560" rx="18" fill="#14181f" stroke="#5c6673" stroke-width="1.5" filter="url(#s)"/>'
                   f'<rect x="{x + 10}" y="80" width="300" height="540" rx="11" fill="#0e1722"/>'
                   f'<circle cx="{x + 160}" cy="95" r="5" fill="#000"/>')
        say(x + 30, 100, "02:16", 12, soft)
        say(x + 290, 100, "ntfy" if x < 700 else "private", 12, soft, 400, "end")

    phone(30, "1. The question arrives", "one message for each problem")
    box(48, 118, 284, 412)
    lines(64, 146, ["🗳️ REVIEW ONLY", "Backup box left the network"], 20, size=15, weight=700)
    lines(64, 192, ["No device action by this reply.", "Client: backup box | IP: x.x.x.x"], fill=soft)
    lines(64, 242, ["What this is"], fill=sky, weight=700)
    lines(64, 260, ["A known device left the network."])
    lines(64, 288, ["Why you're asked"], fill=sky, weight=700)
    lines(64, 306, ["Disconnects of watched devices are", "flagged when unusual."])
    lines(64, 352, ["If vetted wrongly"], fill=sky, weight=700)
    lines(64, 370, ["A failing or unplugged device could", "stay hidden."])
    lines(64, 416, ["Buttons work once, for 24 hours."], fill=soft)
    out.append('<path d="M64 434 H316" stroke="#364b60"/>')
    for i, text in enumerate(("Agent review", "Human later", "Not relevant")):
        say(64 + 126 * i, 462, text, 12.5, sky, 700, ("start", "middle", "end")[i])
    lines(64, 490, ["looks only", ], size=11, fill=soft)
    say(190, 490, "stays open", 11, soft, 400, "middle")
    say(316, 490, "closes it", 11, soft, 400, "end")

    phone(390, "2. You get a receipt", "after one press")
    box(408, 118, 284, 196)
    lines(424, 146, ["🗳️ RECEIPT"], size=15, weight=700)
    lines(424, 172, ["AGENT: Backup box left the network"], weight=700)
    lines(424, 198, ["Client: backup box | IP: x.x.x.x"], fill=soft)
    lines(424, 226, ["• This item is now pending review", "• The review queue updates within", "   about 2 minutes", "• No device action was taken by", "   this reply"])
    box(408, 336, 284, 116, "#1b2b3d")
    lines(424, 364, ["What happens next"], fill=sky, weight=700)
    lines(424, 386, ["Seravo-0/2 reads the alert and a", "fresh status check. If it is not sure,", "the question comes back to you."])

    phone(750, "3. Or decide on a bigger page", "opens only on listed devices")
    say(770, 134, "Architect Review", 20, pale, 700)
    say(770, 156, "Pending (1)", 13, sky)
    lines(770, 180, ["Decisions close reviews only.", "No repair or command runs."], fill=soft)
    box(768, 216, 284, 250)
    lines(784, 242, ["P3 · example-042"], size=12, fill=soft)
    lines(784, 266, ["Backup box left the network"], size=15, weight=700)
    lines(784, 296, ["Task Status: failed", "Verdict: needs human", "Reason: the backup box did not", "answer the status check."])
    for i, (text, fill) in enumerate((("Approve", "#75e1bd"), ("Deny", "#ffb8ac"), ("Dismiss", "#aae1ff"))):
        button(784 + 86 * i, 396, 80, text, fill)

    out.append('<g fill="none" stroke="#4a678c" stroke-width="2.6"><path d="M356 350 H380" marker-end="url(#flow)"/><path d="M716 350 H740" marker-end="url(#flow)"/></g>')
    empty = draw(dict(title="What an approval looks like on the phone", w=1100, h=660, nodes={}, lines=[]))
    return empty.replace("</svg>", "\n".join(out) + "\n</svg>")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    for name, spec in DIAGRAMS.items():
        (here / f"{name}.svg").write_text(draw(spec), encoding="utf-8")
    (here / "phone-approvals.svg").write_text(phone_approvals(), encoding="utf-8")
    print(f"{len(DIAGRAMS) + 1} diagrams written")
