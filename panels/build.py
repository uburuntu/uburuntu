"""Draws the project panels, each in light and dark, with no dependencies.

Run: python3 panels/build.py [--drafts]

Each scene is one function below. Timelines run from 0 to 10 and are stretched to LOOP seconds.
To add a project, write a scene, add it to PANELS and link the two SVGs from readme.md.
"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
LOOP = 8
S, L, R = 300, 28, 272
THEMES = {"dark": dict(bg="#0d1117", edge="#30363d", line="#7d8590", text="#e6edf3", dim="#8b949e", acc="#ffb000"),
          "light": dict(bg="#ffffff", edge="#d1d9e0", line="#818b98", text="#1f2328", dim="#59636e", acc="#c2500a")}
FONT = {k: bytes.fromhex(v) for k, v in {
    "!": "00005F0000", "'": "0005030000", ",": "0050300000", "-": "0808080808", ".": "0060600000", ":": "0036360000", "?": "0201510906",
    "0": "3E5149453E", "1": "00427F4000", "2": "4261514946", "3": "2141454B31", "4": "1814127F10", "5": "2745454539", "6": "3C4A494930", "7": "0171090503", "8": "3649494936", "9": "064949291E",
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941", "F": "7F09090901", "G": "3E4149497A", "H": "7F0808087F", "I": "00417F4100", "J": "2040413F01", "K": "7F08142241", "L": "7F40404040", "M": "7F020C027F", "N": "7F0408107F", "O": "3E4141413E", "P": "7F09090906", "Q": "3E4151215E", "R": "7F09192946", "S": "4649494931", "T": "01017F0101", "U": "3F4040403F", "V": "1F2040201F", "W": "3F4038403F", "X": "6314081463", "Y": "0708700807", "Z": "6151494543",
    "a": "2054545478", "b": "7F48444438", "c": "3844444420", "d": "384444487F", "e": "3854545418", "f": "087E090102", "g": "0C5252523E", "h": "7F08040478", "i": "00447D4000", "j": "2040443D00", "k": "7F10284400", "l": "00417F4000", "m": "7C04180478", "n": "7C08040478", "o": "3844444438", "p": "7C14141408", "q": "081414187C", "r": "7C08040408", "s": "4854545420", "t": "043F444020", "u": "3C4040207C", "v": "1C2040201C", "w": "3C4030403C", "x": "4428102844", "y": "0C5050503C", "z": "4464544C44",
}.items()}
FONT |= {"g": (0x38, 0x144, 0x144, 0x144, 0xFC), "p": (0x1FC, 0x44, 0x44, 0x44, 0x38), "q": (0x38, 0x44, 0x44, 0x44, 0x1FC), "y": (0x3C, 0x140, 0x140, 0x140, 0xFC)}


def curve(a, b, c, d, n=10):
    """Points along a cubic Bezier."""
    return [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * c[i] + t ** 3 * d[i] for i in (0, 1)) for t in (k / n for k in range(n + 1))]


class Panel:
    """Shapes plus their keyframes. `rest` is the state shown when the viewer prefers reduced motion."""

    def __init__(self, colours):
        self.c, self.css, self.body = colours, [], []

    def add(self, s):
        self.body.append(s)

    def key(self, frames, rest="opacity:1", ease="linear"):
        k = f"k{len(self.css)}"
        frames = [(0, frames[0][1])] + frames + [(10, frames[-1][1])]
        self.css.append(f"@keyframes {k}{{" + "".join(f"{t * 10:.4g}%{{{v}}}" for t, v in frames) + f"}}.{k}{{{rest};animation:{k} {LOOP}s {ease} infinite}}")
        return k

    def show(self, a, b=9.8, rest=None, fade=.15):
        return self.key([(a, "opacity:0"), (a + fade, "opacity:1"), (b - fade, "opacity:1"), (b, "opacity:0")], f"opacity:{int(b == 9.8) if rest is None else rest}")

    def hide(self, a, b, lo=0, fade=.1, rest=1):
        return self.key([(a, "opacity:1"), (a + fade, f"opacity:{lo}"), (b - fade, f"opacity:{lo}"), (b, "opacity:1")], f"opacity:{rest}")

    def path(self, d, col="line", cls="", w=1.4, fill="none", extra=""):
        self.add(f'<path class="{cls}" d="{d}" stroke="{self.c.get(col, col)}" stroke-width="{w}" fill="{self.c.get(fill, fill)}" {extra}/>')

    def rect(self, x, y, w, h, col="line", cls="", rx=4, sw=1.4, fill="none", extra=""):
        self.add(f'<rect class="{cls}" x="{x:.4g}" y="{y:.4g}" width="{w}" height="{h}" rx="{rx}" stroke="{self.c.get(col, col)}" stroke-width="{sw}" fill="{self.c.get(fill, fill)}" {extra}/>')

    def circle(self, x, y, r, col="line", cls="", sw=1.4, fill="none", extra=""):
        self.add(f'<circle class="{cls}" cx="{x:.4g}" cy="{y:.4g}" r="{r}" stroke="{self.c.get(col, col)}" stroke-width="{sw}" fill="{self.c.get(fill, fill)}" {extra}/>')

    def text(self, s, x, y, col="dim", cls="", anchor="start"):
        self.add(f'<text class="{cls}" x="{x:.4g}" y="{y}" text-anchor="{anchor}" fill="{self.c[col]}">{s}</text>')

    TINT = 'fill-opacity=".16"'

    def packet(self, points, col="acc", r=4):
        """A dot travelling through (time, x, y) points."""
        at = lambda x, y, o: f"transform:translate({x:.1f}px,{y:.1f}px);opacity:{o}"
        (t0, x0, y0), (t1, x1, y1) = points[0], points[-1]
        k = self.key([(t0, at(x0, y0, 0)), (t0 + .08, at(x0, y0, 1))] + [(t, at(x, y, 1)) for t, x, y in points[1:]] + [(t1 + .1, at(x1, y1, 0))], "opacity:0")
        self.circle(0, 0, r, "none", k, fill=col)

    def tick(self, x, y, a):
        """A round check badge that appears at time a."""
        k = self.show(a)
        self.circle(x, y, 9, "bg", k, 2, "acc")
        self.path(f"M{x - 4} {y}l3 3 5-6", "bg", k, 2)

    def caption(self, steps):
        """Dot-matrix status line from (text, start) pairs."""
        p = 1.95
        for i, (s, a) in enumerate(steps):
            x, d = 0, ""
            for ch in s:
                if ch == " ":
                    x += 4
                    continue
                cols = list(FONT[ch])
                while cols[0] == 0: cols.pop(0)
                while cols[-1] == 0: cols.pop()
                d += "".join(f"M{L + 1 + (x + j) * p:.1f} {260 + b * p:.1f}h.01" for j, v in enumerate(cols) for b in range(9) if v >> b & 1)
                x += len(cols) + 1
            assert L + x * p < R, f"caption too wide: {s}"
            self.path(d, "acc", self.show(a, steps[i + 1][1] if i + 1 < len(steps) else 9.8), 2.05)

    def svg(self, title, tag):
        c = self.c
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" role="img"><title>{title}: {tag}</title>
<style>path,rect,circle{{stroke-linecap:round;stroke-linejoin:round}}text{{font:12px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}.t{{font:600 18px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}.u{{font:12.5px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}.s{{font-size:10px}}{"".join(self.css)}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x=".7" y=".7" width="{S - 1.4}" height="{S - 1.4}" rx="10" fill="{c["bg"]}" stroke="{c["edge"]}" stroke-width="1.4"/><text class="t" x="{L}" y="35" fill="{c["text"]}">{title}</text><text x="{L}" y="53" fill="{c["dim"]}">{tag}</text>
{"".join(self.body)}</svg>
'''


def meridian(p):
    p.path("M28 230H272", extra='stroke-dasharray="1 6"')
    # Direct route, stopped by the wall
    p.path("M68 200H132", cls=p.hide(2.2, 9.9, .3, rest=.3), extra='stroke-dasharray="2 5"')
    p.packet([(.6, 68, 200), (1.7, 129, 200), (1.8, 129, 200)])
    hit = p.key([(1.7, "transform:translate(129px,200px) scale(.2);opacity:0"), (1.75, "transform:translate(129px,200px) scale(.4);opacity:1"), (2.5, "transform:translate(129px,200px) scale(1.6);opacity:0")], "opacity:0")
    p.circle(0, 0, 11, "acc", hit)
    for row in range(6):
        for x, w in (((135, 14), (151, 14)) if row % 2 else ((135, 6), (143, 14), (159, 6))):
            p.rect(x, 157 + row * 12, w, 10, "text", rx=1.5, fill="text", extra='fill-opacity=".1"')
    # The way over it
    legs = [((51, 170), (52, 125), (85, 104), (131, 104)), ((169, 104), (215, 104), (246, 125), (247, 168))]
    for (a, b, c, d), t in zip(legs, (3.9, 4.7)):
        k = p.key([(t, "stroke-dashoffset:1;opacity:0"), (t + .05, "stroke-dashoffset:1;opacity:1"), (t + .8, "stroke-dashoffset:0;opacity:1"), (9.6, "stroke-dashoffset:0;opacity:1"), (9.8, "stroke-dashoffset:0;opacity:0")])
        p.path(f"M{a[0]} {a[1]}C{b[0]} {b[1]} {c[0]} {c[1]} {d[0]} {d[1]}", "acc", k, 1.8, extra='pathLength="1" stroke-dasharray="1 1"')
    pts = curve(*legs[0]) + curve(*legs[1])
    for i in range(5):
        a = 5.6 + i * .6
        p.packet([(a + j * 1.3 / (len(pts) - 1), x, y) for j, (x, y) in enumerate(pts)], "text" if i % 2 else "acc")
    # Phone, relay, server
    p.rect(36, 170, 30, 54, "text", rx=6, fill="bg")
    p.rect(40, 178, 22, 36, "none", rx=2, fill="acc", extra=p.TINT)
    p.path("M47 174h8M48 219h6", "text")
    p.circle(150, 104, 19, "text", fill="bg")
    p.path("M141 100h17l-4-4M159 108h-17l4 4", "acc", w=1.8)
    p.text("relay", 150, 80, anchor="middle")
    for i in range(3):
        y = 170 + i * 18
        p.rect(222, y, 50, 15, "text", rx=3, fill="bg")
        p.path(f"M229 {y + 7.5}h16", "line")
        p.circle(264, y + 7.5, 2, "none", p.key([(t + i * .3, f"opacity:{o}") for t, o in ((0, 1), (2, .3), (2.4, 1), (5, .3), (5.4, 1), (7.4, .3), (7.8, 1))]), fill="acc")
    p.tick(272, 168, 7)
    p.caption([("connect directly", .4), ("path blocked", 1.9), ("go through a relay", 3.8), ("connected", 6.9)])


def rattlesql(p):
    power = p.key([(4.8, "opacity:1"), (4.85, "opacity:.12"), (5, "opacity:.5"), (5.05, "opacity:.12"), (5.8, "opacity:.12"), (6, "opacity:1")])
    p.add(f'<g class="{power}">')
    leaves, mid, y = (28, 94, 160, 226), (84, 216), 160
    edge = lambda x0, y0, x1, y1: f"M{x0} {y0}C{x0} {y0 + 12} {x1} {y1 - 12} {x1} {y1}"
    p.path("".join(edge(150 + (-14 if m < 150 else 14), 92, m, 112) for m in mid) + "".join(edge(mid[i // 2] + (-14 if i % 2 == 0 else 14), 132, x + 23, y) for i, x in enumerate(leaves)))
    for d, a in ((edge(164, 92, 216, 112), .7), (edge(202, 132, 183, y), 1.2)):
        p.path(d, "acc", p.show(a, 4.8), 2.2)
    for x, yy in ((150, 72), (84, 112), (216, 112)):
        p.rect(x - 27, yy, 54, 20, "text", rx=5, fill="bg")
        p.path(f"M{x - 9} {yy}v20M{x + 9} {yy}v20", "line")
        for i in range(3): p.circle(x - 18 + i * 18, yy + 10, 2, "none", fill="acc")
    x = leaves[2]
    bars = lambda x, y, ws, col, k=("", ""): [p.path(f"M{x + 9} {y + 10 + 9 * i}h{w}", col, cls, 2.6) for i, (w, cls) in enumerate(zip(ws, k))]
    for lx, ws in zip(leaves, ((28, 17), (20, 28), None, (24, 14))):
        p.rect(lx, y, 46, 29, fill="bg")
        if ws: bars(lx, y, ws, "line")
    a, b = p.hide(3.7, 7.35), p.hide(4.3, 7.35)
    bars(x, y, (28, 21), "line", (a, b))
    bars(x, y, (16, 28), "acc", (p.show(3.7, 7.3), p.show(4.3, 7.3)))
    p.rect(x, y + 44, 46, 29, extra='stroke-dasharray="3 4"')
    p.text("journal", x - 10, y + 63, anchor="end")
    lift, home = "transform:translateY(44px);opacity:1", "transform:none;opacity:"
    p.add(f'<g class="{p.key([(1.9, home + "0"), (2, home + "1"), (3, lift), (6.2, lift), (7.3, home + "1"), (7.45, home + "0")], "opacity:0", "cubic-bezier(.5,0,.3,1)")}">')
    p.rect(x, y, 46, 29, "text", fill="bg")
    bars(x, y, (28, 21), "text")
    p.add("</g></g>")
    p.path("M158 104L128 156H148L140 200L174 142H153Z", "acc", p.show(4.85, 5.9), 2, "acc", p.TINT)
    p.rect(x, y, 46, 29, "acc", p.show(7.5), sw=2)
    p.tick(x + 46, y, 7.7)
    p.caption([("find the page", .4), ("save the old copy", 1.8), ("write the new one", 3.4), ("power cut", 4.8), ("restore the old page", 6), ("data intact", 7.6)])


def derp(p):
    # Someone asks
    p.circle(42, 84, 13, "line")
    p.circle(42, 80, 4, "line")
    p.path("M34.5 93.5c1-8 14-8 15 0", "line")
    k = p.show(.4)
    p.path("M70 70h170a9 9 0 0 1 9 9v11a9 9 0 0 1-9 9H64l-3 3V79a9 9 0 0 1 9-9Z", "line", k, fill="bg")
    p.text("Is London getting warmer?", 74, 89, "text", "u " + k)
    # The bot picks its tools
    p.path("M42 126v-5M31 126h22a5 5 0 0 1 5 5v13a5 5 0 0 1-5 5H31a5 5 0 0 1-5-5v-13a5 5 0 0 1 5-5Z", "text", fill="acc", extra=p.TINT)
    p.circle(42, 119, 2, "none", p.show(1.2, 7.4, 1), fill="acc")
    blink = p.key([(t, f"transform:scaleY({v})") for t, v in ((2.9, 1), (3, .1), (3.1, 1), (6.4, 1), (6.5, .1), (6.6, 1))], "transform:none;transform-box:fill-box;transform-origin:center")
    p.path("M37 135v4M47 135v4", "text", blink, 2.6)
    p.path("M62 138H80M116 138h18M170 138h18", "line", extra='stroke-dasharray="1 5"')
    for x, a, b in ((80, 2, 3.7), (134, 3.7, 5.3), (188, 5.3, 7)):
        p.rect(x, 120, 36, 36, "line", rx=9, fill="bg")
        p.rect(x, 120, 36, 36, "acc", p.show(a, b), 9, 2, "acc", p.TINT)
    p.circle(96, 136, 7, "text", sw=1.8)
    p.path("M101.5 141.5l5 5", "text", w=2.4)
    p.path("M144 132l6 6-6 6M154 145h7", "text", w=2)
    p.path("M197 147h18", "text", w=1.8)
    p.path("M200 143v-5M206 143v-9M212 143v-14", "text", w=3)
    # A chart comes back
    k = p.show(5.3)
    p.path("M70 170h193a9 9 0 0 1 9 9v52a9 9 0 0 1-9 9H61v-61a9 9 0 0 1 9-9Z", "acc", k, fill="acc", extra='fill-opacity=".08"')
    p.text("Yes. Here’s the trend.", 74, 189, "text", "u " + p.show(7.3))
    for i, h in enumerate((7, 10, 8, 13, 12, 18, 21, 26)):
        g = p.key([(5.5 + i * .18, "transform:scaleY(0)"), (6 + i * .18, "transform:scaleY(1)"), (9.7, "transform:scaleY(1)"), (9.8, "transform:scaleY(0)")], "transform:none;transform-box:fill-box;transform-origin:bottom", "ease-out")
        p.rect(75 + i * 23.5, 230 - h, 15, h, "none", g, 2, fill="acc", extra=f'fill-opacity="{.45 + i * .078:.2f}"')
    p.caption([("read the message", .4), ("search the web", 2), ("run the code", 3.7), ("draw the chart", 5.3), ("answer sent", 7.4)])


def feedforge(p):
    # Side, shares, stock and price from an ITCH 5.0 Add Order message, as in FeedForge's demo.
    fields = [("side", "42", "buy", 0, 0), ("shares", "00 00 00 FA", "250", 1, 0), ("stock", "46 46 4F 52 47 45 20 20", "FFORGE", 0, 1), ("price", "00 1C 44 54", "185.2500", 0, 2)]
    cw, x0, y0, rh = 27, 42, 70, 20
    p.path("M36 66h-6v66h6M264 66h6v66h-6", "line")
    times = [4 + i * .85 for i in range(4)]
    for (name, raw, value, col, row), t in zip(fields, times):
        cells = raw.split()
        p.rect(x0 + col * cw + 1, y0 + row * rh, len(cells) * cw - 2, rh - 3, "acc", p.show(t), 4, 1.4, "acc", p.TINT)
        for j, b in enumerate(cells):
            p.text(b, x0 + (col + j + .5) * cw, y0 + row * rh + 12.5, "text", p.show(.3 + (row * 8 + col + j) * .05), "middle")
    scan = p.key([(2, "transform:none;opacity:0"), (2.1, "transform:none;opacity:1"), (3.7, "transform:translateY(62px);opacity:1"), (3.8, "transform:translateY(62px);opacity:0")], "opacity:0")
    p.path("M34 68H266", "acc", scan, 2)
    # The generated decoder
    p.path("M150 132v9M150 183v7", "line")
    pins = "".join(f"M{132 + i * 9} 144v-4M{132 + i * 9} 180v4M{127} {149 + i * 9}h-4M{173} {149 + i * 9}h4" for i in range(4) if i != 2) + "M150 144v-4M150 180v4"
    p.path(pins, "text")
    p.rect(127, 144, 46, 36, "text", rx=5, fill="bg")
    pulse = p.key([(t + d, f"opacity:{o}") for t in times for d, o in ((0, 0), (.15, 1), (.7, 0))], "opacity:0")
    p.rect(127, 144, 46, 36, "acc", pulse, 5, 2, "acc", p.TINT)
    p.text("C++20", 150, 166, "text", anchor="middle")
    for i, ((name, _, value, *_), t) in enumerate(zip(fields, times)):
        x, y = L + i % 2 * 124, 192 + i // 2 * 26
        p.rect(x, y, 120, 22)
        p.text(name, x + 9, y + 15)
        p.text(value, x + 111, y + 15, "text", p.show(t + .4), "end")
    p.caption([("raw market bytes", .4), ("validate the message", 2), ("decode the fields", 3.9), ("typed values", 7.5)])


def throttler(p):
    # Requests drop into a funnel and leave one per tick
    slots = [(150, 118), (141, 105), (159, 105), (132, 92), (150, 92), (168, 92), (123, 79), (177, 79)]
    p.path("M150 178v14", "line", extra='stroke-dasharray="1 5"')
    for i in range(8):
        p.path(f"M{45 + 30 * i} 222v7", "line")
    p.path("M28 229H272", "line")
    for i, (x, y) in enumerate(slots):
        drop, go, end = .5 + i * .14, 2.8 + i * .72, 45 + 30 * i
        at = lambda x, y, o=1: f"transform:translate({x}px,{y}px);opacity:{o}"
        k = p.key([(drop, at(x + (i % 3 - 1) * 8, 62, 0)), (drop + .1, at(x + (i % 3 - 1) * 8, 66)), (drop + .5, at(x, y)), (go, at(x, y)), (go + .3, at(150, 128)), (go + .5, at(150, 152)), (go + .7, at(150, 184)), (go + 1.05, at(end, 212)), (9.6, at(end, 212)), (9.8, at(end, 212, 0))], at(end, 212))
        p.circle(0, 0, 5.5, "none", k, fill="acc")
    p.path("M96 70L140 124V134H160V124L204 70", "text", w=1.8)
    p.path("M88 70h8M204 70h8", "text", w=1.8)
    p.circle(150, 156, 18, "text", sw=1.8, fill="bg")
    p.path("M150 138v-4M146 134h8M164 143l3-3", "text", w=1.8)
    turn = p.key([(2.8, "transform:rotate(0deg)"), (8.56, "transform:rotate(2880deg)")], "transform:none;transform-origin:150px 156px")
    p.circle(150, 156, 18, "none", p.show(2.8, 8.6), fill="acc", extra=p.TINT)
    p.path("M150 156V145", "acc", turn + '" style="transform-origin:150px 156px', 2.2)
    p.circle(150, 156, 2, "none", fill="acc")
    p.text("time", R, 245, anchor="end")
    p.caption([("requests pile up", .4), ("one at a time", 2.7), ("limit respected", 8.3)])


def exchequer(p):
    # UK share matching: same day, then the next 30 days, then the Section 104 pool
    cols = (66, 150, 234)
    for x, name in zip(cols, ("same day", "30 days", "pool")):
        p.text(name, x, 112, "dim", anchor="middle")
    for x in cols[:2]:
        p.rect(x - 15, 70, 30, 27, "text", rx=4, fill="bg")
        p.path(f"M{x - 15} 78h30M{x - 7} 67v6M{x + 7} 67v6", "text")
    p.rect(cols[0] - 3, 84, 7, 7, "none", rx=2, fill="acc")
    p.path(f"M{cols[1] - 9} 84h18M{cols[1] - 9} 91h11", "acc", w=3)
    for i in range(3):
        y = 92 - i * 8
        p.path(f"M{cols[2] - 15} {y - 4}v4c0 6 30 6 30 0v-4", "text", fill="bg")
        p.add(f'<ellipse cx="{cols[2]}" cy="{y - 4}" rx="15" ry="4.5" stroke="{p.c["text"]}" stroke-width="1.4" fill="{p.c["acc"]}" fill-opacity="{.16 if i == 2 else 0}"/>')
    q, gap = 13, 17
    target = [(150 - 2.5 * gap + 2 + (i % 5) * gap, 190 + i // 5 * gap) for i in range(10)]
    p.rect(150 - 2.5 * gap - 6, 182, 5 * gap + 12, 2 * gap + 12, "line", rx=6)
    for x, y in target: p.rect(x, y, q, q, "line", p.show(.5), 3, 1.2, extra='stroke-dasharray="2 3"')
    p.text("sold", 150 - 2.5 * gap - 14, 212, anchor="end")
    n = 0
    for c, (x, have, take, start, op) in enumerate(((cols[0], 3, 3, 2, 1), (cols[1], 3, 3, 3.7, .65), (cols[2], 8, 4, 5.4, .35))):
        per = 4 if have > 3 else 3
        for i in range(have):
            sx, sy = x - per * gap / 2 + 2 + (i % per) * gap, 121 + i // per * gap
            k = ""
            j = i - (have - take)
            if j >= 0:
                tx, ty = target[n]
                n += 1
                t, move = start + j * .25, f"transform:translate({tx - sx:.1f}px,{ty - sy:.1f}px);opacity:"
                k = p.key([(t, "transform:none;opacity:1"), (t + .7, move + "1"), (9.6, move + "1"), (9.7, move + "0"), (9.75, "transform:none;opacity:0"), (9.95, "transform:none;opacity:1")], move + "1", "cubic-bezier(.4,0,.2,1)")
            p.rect(sx, sy, q, q, "acc", k, 3, 1.2, "acc", f'fill-opacity="{op}"')
    p.rect(150 - 2.5 * gap - 6, 182, 5 * gap + 12, 2 * gap + 12, "acc", p.show(7.4), 6, 2)
    p.tick(150 + 2.5 * gap + 6, 182, 7.6)
    p.caption([("sell 10 shares", .4), ("match the same day", 1.9), ("then the next 30 days", 3.6), ("then the pool", 5.3), ("gain worked out", 7.4)])


def becktype(p):
    # Beck Signal's ss08 and Beck Wayline's ss06 and ss10: the characters stay, only their shapes change
    def token(chars, x, y, cell, size, start, step, swap):
        for i, ch in enumerate(chars):
            end = swap(i)
            p.add(f'<text class="{p.show(start + i * step, end or 9.8, fade=.06)}" x="{x + (i + .5) * cell:.4g}" y="{y}" text-anchor="middle" fill="{p.c["text"]}" style="font-size:{size}px">{ch.replace(">", "&gt;")}</text>')

    x0, cw = 30, 20
    for a, y0, h in ((8, 72, 56), (8.15, 150, 36)):
        p.rect(x0 - 2, y0, 244, h, "none", p.show(a, 9.6, 0), 3, fill="acc", extra='fill-opacity=".2"')
    p.path("M30 109H270M30 173.5H270", "line", extra='stroke-dasharray="1 6" opacity=".6"')
    # [1254376589] becomes a sparkline
    series = "1254376589"
    swap = lambda i: 3.9 + i * .14
    token(f"[{series}]", x0, 109, cw, 23, .4, .1, swap)
    pts = [(x0 + (i + 1.5) * cw, 119 - 4.4 * int(d)) for i, d in enumerate(series)]
    for side, cell in ((1, 0), (-1, 11)):
        x = x0 + (cell + .5) * cw
        p.path(f"M{x + 6 * side} 76h{-6 * side}v48h{6 * side}", "text", p.show(swap(cell)), 1.8)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        p.path(f"M{a[0]:.4g} {a[1]:.4g}L{b[0]:.4g} {b[1]:.4g}", "acc", p.show(swap(i + 1), fade=.1), 2.6)
    p.circle(*pts[-1], 4.5, "none", p.show(swap(10)), fill="acc")
    # [Plan]-->[Ship] becomes a diagram
    text, cw = "[Plan]-->[Ship]", 16
    boxes, arrow = 6.2, 6.9
    token(text, x0, 173.5, cw, 17, 1.8, .08, lambda i: boxes if text[i] in "[]" else arrow if text[i] in "->" else None)
    for cell in (0, 9):
        p.rect(x0 + cell * cw + 7, 155, 6 * cw - 14, 26, "acc", p.show(boxes), 9, 2)
    p.path(f"M{x0 + 6 * cw} 168H{x0 + 9 * cw - 2}m-7-6l7 6-7 6", "acc", p.show(arrow), 2.2)
    # Feature switches
    for x, name, t in ((30, "ss08", 3.5), (134, "ss06 ss10", 5.8)):
        p.rect(x, 210, 28, 16, rx=8)
        p.rect(x, 210, 28, 16, "acc", p.show(t), 8, 1.4, "acc", p.TINT)
        knob = p.key([(t, "transform:none"), (t + .25, "transform:translateX(12px)"), (9.6, "transform:translateX(12px)"), (9.8, "transform:none")], "transform:translateX(12px)")
        p.circle(x + 8, 218, 4.5, "none", knob, fill="text")
        p.text(name, x + 36, 222)
    p.caption([("type plain text", .4), ("switch a feature on", 3.3), ("digits draw a chart", 4.1), ("labels draw a map", 5.8), ("still plain text", 8)])


PANELS = {  # file: scene, title, tag
    "meridian": (meridian, "Meridian", "self-hosted VPN"),
    "rattlesql": (rattlesql, "RattleSQL", "SQLite with proofs, in development"),
    "derp": (derp, "Derp", "AI agent for Telegram groups"),
    "throttler": (throttler, "throttler", "rate limits for asyncio"),
    "becktype": (becktype, "Beck Type", "fonts that draw"),
    "feedforge": (feedforge, "FeedForge", "market data compiler"),
}
DRAFTS = {  # finished scenes that aren't on the profile; build them with --drafts
    "exchequer": (exchequer, "Exchequer", "UK capital gains tax"),
}
if __name__ == "__main__":
    for file, (scene, title, tag) in (PANELS | (DRAFTS if "--drafts" in sys.argv else {})).items():
        for theme, colours in THEMES.items():
            panel = Panel(colours)
            scene(panel)
            (HERE / f"{file}-{theme}.svg").write_text(panel.svg(title, tag))
