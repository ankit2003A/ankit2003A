"""Gamer look shared by every panel: palette, pixel lettering and sprites.

Lettering is the 8x8 grid of "Press Start 2P" (SIL Open Font License 1.1), baked into pixel.json
so the SVGs need no web font.
"""
import json
import os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pixel.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)

THEMES = {
    "dark": {"bg": "#0C0718", "panel": "#170E2B", "line": "#3D2C6B", "text": "#F5F0FF", "muted": "#A99CCB",
             "accent": "#22E6FF", "accent2": "#FF3DCB", "good": "#9DFF3C", "gold": "#FFD23F", "chip": "#21143D",
             "chiptext": "#C9F7FF", "heat": ["#1E1338", "#4A1D7A", "#8B2FC9", "#E03DD0", "#FF9BEA"]},
    "light": {"bg": "#FBFAFF", "panel": "#F1ECFF", "line": "#C8BBEE", "text": "#1C1036", "muted": "#5C4F7D",
              "accent": "#0E7490", "accent2": "#B5127F", "good": "#3F7A00", "gold": "#9A6700", "chip": "#E9E1FF",
              "chiptext": "#4C1D95", "heat": ["#E8E2F8", "#D8B4FE", "#B06AF0", "#8B2FC9", "#4A1D7A"]},
}


def runs(rows, u, uy=None):
    """Rows of booleans -> compact path of horizontal pixel runs."""
    uy = uy or u
    d = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            if row[x]:
                n = x
                while n < len(row) and row[n]:
                    n += 1
                d.append(f"M{x*u:g} {y*uy:g}h{(n-x)*u:g}v{uy*1.06:.3g}h{(x-n)*u:g}z")
                x = n
            else:
                x += 1
    return "".join(d)


def px(x, y, s, size, fill, anchor="start", extra=""):
    """Pixel lettering. (x, y) is the top of the capitals; each character is `size` wide, stretched 1.2x tall."""
    u = size / 8
    w = len(s) * size - u
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    rows = []
    for r in range(9):
        row = []
        for c in s:
            bits = int(DATA["glyphs"][c][r*2:r*2+2], 16) if c in DATA["glyphs"] else 0
            row += [bool(bits >> (7 - i) & 1) for i in range(8)]
        rows.append(row)
    return f'<path transform="translate({x:g} {y:g})" d="{runs(rows, u, u*1.2)}" fill="{fill}"{extra}/>'


GRID = {
    "trophy": [".#######.", "#.#####.#", "#.#####.#", ".#.###.#.", "...###...", "....#....", "....#....", "..#####.."],
    "star": ["....#....", "...###...", "...###...", "#########", ".#######.", "..#####..", ".###.###.", ".#.....#."],
    "scroll": ["########.", "#......#.", "#.####.#.", "#......#.", "#.####.#.", "#......#.", "#.##...#.", "########."],
    "crown": ["#...#...#", "#...#...#", "##.###.##", "#########", "#########", "#.#.#.#.#", "#########", "........."],
    "cap": ["....#....", "..#####..", "#########", "..#####.#", "..#####.#", "..#####.#", "...###..#", "........."],
    "plug": ["..#...#..", "..#...#..", ".#######.", ".#######.", ".#######.", "..#####..", "....#....", "....#...."],
    "heart": [".##...##.", "####.####", "#########", "#########", ".#######.", "..#####..", "...###...", "....#...."],
    "alien": ["#.......#", ".#.....#.", ".#######.", "##.###.##", "#########", "#.#####.#", "#.#...#.#", "..##.##.."],
    "ship": ["....#....", "....#....", "...###...", "...###...", ".#######.", "#########", "#########", "##.###.##"],
}
def sprite(name, x, y, u, fill, extra=""):
    rows = [[c == "#" for c in r] for r in GRID[name]]
    return f'<path transform="translate({x:g} {y:g})" d="{runs(rows, u)}" fill="{fill}"{extra}/>'


def frame(x, y, w, h, t, cut=16, fill=None, stroke=None, opacity=1):
    """HUD panel: two cut corners plus bright corner ticks."""
    d = f"M{x+cut} {y}H{x+w}V{y+h-cut}L{x+w-cut} {y+h}H{x}V{y+cut}Z"
    return (f'<path d="{d}" fill="{fill or t["bg"]}" fill-opacity="{opacity}" stroke="{stroke or t["line"]}"/>'
            f'<path d="M{x} {y+cut+26}V{y+cut}L{x+cut} {y}H{x+cut+26}" fill="none" stroke="{t["accent"]}" stroke-width="2.5"/>'
            f'<path d="M{x+w} {y+h-cut-26}V{y+h-cut}L{x+w-cut} {y+h}H{x+w-cut-26}" fill="none" '
            f'stroke="{t["accent2"]}" stroke-width="2.5"/>')
