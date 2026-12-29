"""Draws the profile banner in light and dark. Run: python3 banner/build.py"""
from pathlib import Path

HERE = Path(__file__).parent
NAME, P, COLS, ROWS, PAD = "Ramzan Bekbulatov", 8, 121, 17, 12
FONT = {k: bytes.fromhex(v) for k, v in {
    "R": "7F09192946", "B": "7F49494936", "a": "2054545478", "m": "7C04180478", "z": "4464544C44", "n": "7C08040478", "e": "3854545418",
    "k": "7F10284400", "b": "7F48444438", "u": "3C4040207C", "l": "00417F4000", "t": "043F444020", "o": "3844444438", "v": "1C2040201C"}.items()}
THEMES = {"light": ("#f6f8fa", "#dfe4ea", "#1f2328", "#e8590c", "#ffc9a3"), "dark": ("#0d1117", "#20262e", "#f0f6fc", "#ffb000", "#6b4d0c")}

dots, x = [], 0
for ch in NAME:
    if ch == " ":
        x += 4
        continue
    cols = FONT[ch].strip(b"\0")
    dots += [(x + i, b) for i, c in enumerate(cols) for b in range(7) if c >> b & 1]
    x += len(cols) + 1
left, top = (COLS - x + 1) // 2, (ROWS - 7) // 2
assert left > 3, "name is too wide"
path = "".join(f"M{(left + a) * P + 4} {(top + b) * P + 4}h.01" for a, b in sorted(dots))
w, h = COLS * P, ROWS * P
for theme, (bg, off, on, accent, glow) in THEMES.items():
    (HERE / f"{theme}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w + 2 * PAD} {h + 2 * PAD}" role="img"><title>{NAME}</title>
<style>.n{{fill:none;stroke-width:6.6;stroke-linecap:round}}.s{{animation:s 9s cubic-bezier(.45,0,.55,1) infinite}}@keyframes s{{from{{transform:translateX(-420px)}}60%,to{{transform:translateX({w + 60}px)}}}}@media(prefers-reduced-motion:reduce){{.s{{animation:none;transform:translateX(-420px)}}}}</style>
<defs><pattern id="o" width="{P}" height="{P}" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1.8" fill="{off}"/></pattern><pattern id="g" width="{P}" height="{P}" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="2.2" fill="{glow}"/></pattern>
<linearGradient id="l"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}"><g class="s"><path d="M100 0H420L320 {h}H0z" fill="url(#l)"/></g></mask></defs>
<rect width="{w + 2 * PAD}" height="{h + 2 * PAD}" rx="10" fill="{bg}"/><g transform="translate({PAD} {PAD})"><rect width="{w}" height="{h}" fill="url(#o)"/><path class="n" stroke="{on}" d="{path}"/><g mask="url(#m)"><rect width="{w}" height="{h}" fill="url(#g)"/><path class="n" stroke="{accent}" d="{path}"/></g></g></svg>
''')
