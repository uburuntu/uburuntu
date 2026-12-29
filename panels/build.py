"""Draws the four project panels in light and dark. Run: python3 panels/build.py"""
from pathlib import Path

HERE = Path(__file__).parent
LOOP = 7  # seconds; the timelines below run from 0 to 10
W, H, L, R = 440, 232, 34, 406
THEMES = {"dark": dict(bg="#0d1117", edge="#30363d", line="#7d8590", text="#e6edf3", dim="#8b949e", acc="#ffb000"),
          "light": dict(bg="#ffffff", edge="#d1d9e0", line="#818b98", text="#1f2328", dim="#59636e", acc="#c2500a")}
FONT = {k: bytes.fromhex(v) for k, v in {
    "!": "00005F0000", "'": "0005030000", ",": "0050300000", "-": "0808080808", ".": "0060600000", ":": "0036360000", "?": "0201510906",
    "0": "3E5149453E", "1": "00427F4000", "2": "4261514946", "3": "2141454B31", "4": "1814127F10", "5": "2745454539", "6": "3C4A494930", "7": "0171090503", "8": "3649494936", "9": "064949291E",
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941", "F": "7F09090901", "G": "3E4149497A", "H": "7F0808087F", "I": "00417F4100", "J": "2040413F01", "K": "7F08142241", "L": "7F40404040", "M": "7F020C027F", "N": "7F0408107F", "O": "3E4141413E", "P": "7F09090906", "Q": "3E4151215E", "R": "7F09192946", "S": "4649494931", "T": "01017F0101", "U": "3F4040403F", "V": "1F2040201F", "W": "3F4038403F", "X": "6314081463", "Y": "0708700807", "Z": "6151494543",
    "a": "2054545478", "b": "7F48444438", "c": "3844444420", "d": "384444487F", "e": "3854545418", "f": "087E090102", "g": "0C5252523E", "h": "7F08040478", "i": "00447D4000", "j": "2040443D00", "k": "7F10284400", "l": "00417F4000", "m": "7C04180478", "n": "7C08040478", "o": "3844444438", "p": "7C14141408", "q": "081414187C", "r": "7C08040408", "s": "4854545420", "t": "043F444020", "u": "3C4040207C", "v": "1C2040201C", "w": "3C4030403C", "x": "4428102844", "y": "0C5050503C", "z": "4464544C44",
}.items()}
FONT |= {"g": (0x38, 0x144, 0x144, 0x144, 0xFC), "p": (0x1FC, 0x44, 0x44, 0x44, 0x38), "q": (0x38, 0x44, 0x44, 0x44, 0x1FC), "y": (0x3C, 0x140, 0x140, 0x140, 0xFC)}


class Panel:
    """Collects shapes and their keyframes. `rest` is the opacity shown when motion is reduced."""

    def __init__(self, c):
        self.c, self.css, self.body, self.n = c, [], [], 0

    def add(self, s):
        self.body.append(s)

    def key(self, frames, rest=1, ease="linear"):
        self.n += 1
        k = f"k{self.n}"
        frames = [(0, frames[0][1])] + frames + [(10, frames[-1][1])]
        self.css.append(f"@keyframes {k}{{" + "".join(f"{t * 10:.4g}%{{{v}}}" for t, v in frames) + f"}}.{k}{{opacity:{rest};animation:{k} {LOOP}s {ease} infinite}}")
        return k

    def show(self, a, b, rest=0, fade=.15):
        return self.key([(a, "opacity:0"), (a + fade, "opacity:1"), (b - fade, "opacity:1"), (b, "opacity:0")], rest)

    def hide(self, a, b, lo=0, rest=1, fade=.1):
        return self.key([(a, "opacity:1"), (a + fade, f"opacity:{lo}"), (b - fade, f"opacity:{lo}"), (b, "opacity:1")], rest)

    def box(self, x, y, w, h, col="line", cls="", extra="", rx=4, fill="none"):
        self.add(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{self.c[col]}" {extra}/>')

    def line(self, d, col="line", cls="", extra=""):
        self.add(f'<path class="{cls}" d="{d}" stroke="{self.c[col]}" {extra}/>')

    def text(self, s, x, y, col="dim", cls="", anchor="start"):
        self.add(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" fill="{self.c[col]}">{s}</text>')

    def packet(self, points, col="acc"):
        """A dot travelling through (time, x, y) points."""
        at = lambda x, y, o: f"transform:translate({x}px,{y}px);opacity:{o}"
        (t0, x0, y0), (t1, x1, y1) = points[0], points[-1]
        k = self.key([(t0, at(x0, y0, 0)), (t0 + .08, at(x0, y0, 1))] + [(t, at(x, y, 1)) for t, x, y in points[1:]] + [(t1 + .1, at(x1, y1, 0))], 0)
        self.add(f'<circle class="{k}" r="4" fill="{self.c[col]}"/>')

    def caption(self, steps):
        """Dot-matrix status line: (text, start) pairs. The last one stays when motion is reduced."""
        p = 2.1
        for i, (s, a) in enumerate(steps):
            last = i == len(steps) - 1
            x, d = 0, ""
            for ch in s:
                if ch == " ":
                    x += 4
                    continue
                cols = list(FONT[ch])
                while cols[0] == 0: cols.pop(0)
                while cols[-1] == 0: cols.pop()
                d += "".join(f"M{L + 1 + (x + j) * p:.1f} {195 + b * p:.1f}h.01" for j, v in enumerate(cols) for b in range(9) if v >> b & 1)
                x += len(cols) + 1
            assert L + x * p < R, s
            self.line(d, "acc", "d " + self.show(a, 9.8 if last else steps[i + 1][1], int(last)))

    def svg(self, title, tag):
        c = self.c
        return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img"><title>{title}: {tag}</title>
<style>path,rect{{stroke-linecap:round;stroke-width:1.2}}path{{fill:none}}.b{{stroke-width:2.5}}.d{{stroke-width:1.9}}text{{font:12.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}.t{{font:600 17px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}{"".join(self.css)}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<rect x=".6" y=".6" width="{W - 1.2}" height="{H - 1.2}" rx="8" fill="{c["bg"]}" stroke="{c["edge"]}"/><text class="t" x="{L}" y="36" fill="{c["text"]}">{title}</text><text x="{R}" y="36" text-anchor="end" fill="{c["dim"]}">{tag}</text>
{"".join(self.body)}</svg>
'''


def meridian(p):
    p.line("M96 145H344", cls=p.hide(2.1, 9.9, .3, .3), extra='stroke-dasharray="2 5"')
    p.line("M213 138l14 14M227 138l-14 14", "text", p.show(1.9, 9.8, 1), 'style="stroke-width:2"')
    for d, a in (("M80 124L189 82", 4.1), ("M251 82L360 124", 4.8)):
        k = p.key([(a, "stroke-dashoffset:1;opacity:1"), (a + .7, "stroke-dashoffset:0;opacity:1"), (9.6, "stroke-dashoffset:0;opacity:1"), (9.8, "stroke-dashoffset:0;opacity:0"), (9.85, "stroke-dashoffset:1;opacity:0")])
        p.line(d, "acc", k, 'pathLength="1" stroke-dasharray="1 1"')
    p.packet([(.6, 96, 145), (1.9, 206, 145), (2.2, 206, 145)])
    for i in range(5):
        a = 5.6 + i * .62
        p.packet([(a, 80, 124), (a + .5, 189, 82), (a + .75, 251, 82), (a + 1.25, 360, 124)], "acc" if i % 2 == 0 else "text")
    for x, y, s in ((34, 124, "device"), (189, 62, "relay"), (344, 124, "server")):
        p.box(x, y, 62, 42, fill=p.c["bg"])
        p.text(s, x + 31, y + 25, "text", anchor="middle")
    p.box(344, 124, 62, 42, "acc", p.show(6.9, 9.8, 1), 'style="stroke-width:2"')
    p.caption([("connect directly", .4), ("path blocked", 2.1), ("route through a relay", 4), ("connected", 6.8)])


def rattlesql(p):
    x, y, up = 189, 124, 62
    power = p.key([(4.2, "opacity:1"), (4.25, "opacity:.14"), (4.4, "opacity:.5"), (4.45, "opacity:.14"), (5.4, "opacity:.14"), (5.6, "opacity:1")])
    p.add(f'<g class="{power}">')
    rows = lambda x, y, ws, col, cls=("", "", ""): [p.line(f"M{x + 12} {y + 11 + 10 * i}h{w}", col, "b " + k) for i, (w, k) in enumerate(zip(ws, cls)) if w]
    for i, ws in enumerate([(30, 38, 22), (38, 20, 34), None, (24, 38, 30), (36, 28, 38)]):
        p.box(L + i * 77.5, y, 62, 42)
        if ws: rows(L + i * 77.5, y, ws, "line")
    first, rest = p.hide(2.7, 7.05), p.hide(3.5, 7.05)
    rows(x, y, (38, 26, 34), "line", (first, rest, rest))
    rows(x, y, (24, 38, 0), "acc", (p.show(2.7, 7.0), p.show(3.5, 7.0), ""))
    p.box(x, y - up, 62, 42, extra='stroke-dasharray="3 4"')
    lift, down = f"transform:translateY({-up}px);opacity:1", "transform:none;opacity:"
    p.add(f'<g class="{p.key([(.6, down + "0"), (.7, down + "1"), (1.9, lift), (5.8, lift), (7, down + "1"), (7.2, down + "0")], 0, "cubic-bezier(.5,0,.3,1)")}">')
    p.box(x, y, 62, 42, "text", fill=p.c["bg"])
    rows(x, y, (38, 26, 34), "text")
    p.add("</g>")
    p.text("journal", x - 12, y - up + 25, anchor="end")
    p.text("database", L, y - 10)
    p.add("</g>")
    p.box(x, y, 62, 42, "acc", p.show(7.2, 9.8, 1), 'style="stroke-width:2"')
    p.caption([("save the old page", .4), ("write the new one", 2.4), ("power cut", 4.2), ("restore the old page", 5.5), ("data intact", 7.3)])


def derp(p):
    ys = (73, 121, 169)
    p.line("M134 82L194 112M194 132L144 154" + "".join(f"M256 121L318 {y}" for y in ys))
    p.box(L, 62, 100, 40, rx=10)
    p.line("M48 77h58M48 88h36", "text", "b " + p.show(.4, 9.8, 1))
    p.box(L, 134, 110, 40, rx=10)
    p.line("M48 149h76", "acc", "b " + p.show(7, 9.8, 1))
    p.line("M48 160h52", "acc", "b " + p.show(7.5, 9.8, 1))
    p.packet([(.9, 134, 82), (1.8, 194, 112)], "text")
    p.packet([(2.2, 256, 121), (2.9, 318, 73), (3.4, 318, 73), (4, 256, 121)])
    p.packet([(4.3, 256, 121), (5, 318, 121), (5.5, 318, 121), (6.1, 256, 121)])
    p.packet([(6.4, 194, 132), (7, 144, 154)])
    for y, s in zip(ys, ("web search", "code", "images")):
        p.box(318, y - 15, 88, 30, fill=p.c["bg"])
        p.text(s, 362, y + 4, "text", anchor="middle")
    p.box(318, 58, 88, 30, "acc", p.show(2.8, 4), 'style="stroke-width:2"')
    p.box(318, 106, 88, 30, "acc", p.show(4.9, 6.1), 'style="stroke-width:2"')
    p.box(194, 98, 62, 46, fill=p.c["bg"], rx=6)
    p.text("agent", 225, 125, "text", anchor="middle")
    p.box(194, 98, 62, 46, "acc", p.show(1.8, 7), 'style="stroke-width:2"', rx=6)
    p.caption([("read the message", .4), ("search the web", 2.1), ("run the code", 4.2), ("write the answer", 6.2), ("answer sent", 7.7)])


def feedforge(p):
    # Side, shares, stock and price from an ITCH 5.0 Add Order message, as in FeedForge's demo.
    fields = [("side", "42", "buy"), ("shares", "00 00 00 FA", "250"), ("stock", "46 46 4F 52 47 45 20 20", "FFORGE"), ("price", "00 1C 44 54", "185.2500")]
    w, i = (R - L) / 17, 0
    p.box(L, 62, R - L, 28)
    p.add(f'<g class="{p.show(.3, 9.8, 1)}">')
    for j, b in enumerate(" ".join(f[1] for f in fields).split()):
        p.text(b, f"{L + (j + .5) * w:.1f}", 80, "text", anchor="middle")
    p.add("</g>")
    k = p.key([(2.2, "transform:none;opacity:0"), (2.3, "transform:none;opacity:1"), (3.9, f"transform:translateX({16 * w:.1f}px);opacity:1"), (4, f"transform:translateX({16 * w:.1f}px);opacity:0")], 0)
    p.box(L, 62, f"{w:.1f}", 28, "acc", k, 'style="stroke-width:2"')
    for n, (name, raw, value) in enumerate(fields):
        size, a, bx = len(raw.split()), 4.2 + n * .7, L + n * 95
        k = p.show(a, 9.8, 1)
        x0, mid = L + i * w, L + (i + size / 2) * w
        p.box(f"{x0 + 1:.1f}", 62, f"{size * w - 2:.1f}", 28, "acc", k)
        p.line(f"M{mid:.1f} 90V104H{bx + 43.5}V122", "acc", k)
        p.box(bx, 122, 87, 46)
        p.text(name, bx + 10, 140)
        p.text(value, bx + 10, 158, "text", k)
        i += size
    p.caption([("raw market bytes", .4), ("validate the message", 2.2), ("decode the fields", 4.1), ("typed values", 7.2)])


PANELS = {"meridian": (meridian, "Meridian", "self-hosted VPN"), "rattlesql": (rattlesql, "RattleSQL", "SQLite with proofs, in development"),
          "derp": (derp, "Derp", "AI agent for Telegram groups"), "feedforge": (feedforge, "FeedForge", "market data compiler")}
for file, (draw, title, tag) in PANELS.items():
    for theme, colours in THEMES.items():
        panel = Panel(colours)
        draw(panel)
        (HERE / f"{file}-{theme}.svg").write_text(panel.svg(title, tag))
