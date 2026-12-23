"""Original animated scenery shared by the hero and the panels. Every scene is 226 units tall."""
LOOP = 'repeatCount="indefinite"'
CHUTES = ["#FF8A3D", "#FFD23F", "#22E6FF", "#FF3DCB", "#9DFF3C"]


def move(v, d, kind="translate", more=""):
    return f'<animateTransform attributeName="transform" type="{kind}" values="{v}" dur="{d}s" {more} {LOOP}/>'


def lin(i, *cs):
    return (f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">'
            + "".join(f'<stop offset="{k/(len(cs)-1):g}" stop-color="{q}"/>' for k, q in enumerate(cs)) + '</linearGradient>')


DEFS = (lin("sky", "#2F6FA8", "#7DB9D9", "#E8D9A8") + lin("night", "#0B0620", "#2A1458", "#6B2A7E")
        + '<linearGradient id="beam"><stop offset="0" stop-color="#FFF3B0" stop-opacity=".6"/><stop offset="1" '
          'stop-color="#FFF3B0" stop-opacity="0"/></linearGradient>')
PLANE = ('<path d="M0 12l14-6h52l10-12h8l-4 14 14 4-14 6H16z" fill="#2B3550"/><path d="M36 12h20l-14 16h-8z" fill="#1B2338"/>')


def canopy(col):
    return (f'<path d="M-20 0a20 17 0 0 1 40 0l-7-4-6 4-7-4-7 4-6-4z" fill="{col}"/>'
            f'<path d="M-19 0L0 24 19 0M-7 0L0 24 7 0" stroke="#fff" stroke-width=".8" fill="none"/>')


def car():
    wheel = lambda x: (f'<g transform="translate({x} 32)"><circle r="9" fill="#05030C" stroke="#A99CCB" stroke-width="2"/><g>'
                       f'{move("0;360", .5, "rotate")}<path d="M-6 0H6M0-6V6" stroke="#A99CCB" stroke-width="1.5"/></g></g>')
    return ('<path d="M118 20l110-14v34z" fill="url(#beam)"/><path d="M0 30V18l22-4L40 2h34l20 13 24 5v12z" fill="#FF3DCB"/>'
            '<path d="M30 14L43 5h13v9zM60 5h12l13 9H60z" fill="#22E6FF"/><path d="M0 20h5v5H0z" fill="#FF4D4D"/>'
            f'<path d="M112 21h6v5h-6z" fill="#FFF3B0"/>{wheel(24)}{wheel(92)}')


def road(w):
    return (f'<rect y="172" width="{w}" height="54" fill="#0E0A1F"/><path d="M0 173h{w}" stroke="#FF3DCB" stroke-width="2"/>'
            f'<path d="M0 206h{w+60}" stroke="#FFD23F" stroke-width="3" stroke-dasharray="26 26"><animate '
            f'attributeName="stroke-dashoffset" values="0;52" dur=".45s" {LOOP}/></path>')


def skyline(w):
    out = []
    for layer, (n, base, col, dur, win) in enumerate([(7, 150, "#2B1B57", 40, "#7C5CD6"), (3, 172, "#160D33", 20, "#FFD23F")]):
        tile, lit, x = "", "", 0
        while x < w:
            n = (n * 1103 + 377) % 9973
            bw = min(34 + n % 28, w - x)
            bh = 40 + n % (70 if layer else 95)
            tile += f"M{x} {base}V{base-bh}h{bw}V{base}z"
            for wy in range(base - bh + 8, base - 8, 13):
                for wx in range(x + 6, x + bw - 6, 11):
                    n = (n * 1103 + 377) % 9973
                    if n % 3 == 0:
                        lit += f"M{wx} {wy}h4v5h-4z"
            x += bw
        both = f'<path d="{tile}" fill="{col}"/><path d="{lit}" fill="{win}" opacity=".8"/>'
        out.append(f'<g>{move(f"0 0;{-w} 0", round(dur * w / 462))}{both}<g transform="translate({w} 0)">{both}</g></g>')
    return "".join(out)


def island(w, drops, minimap=True, sky=True):
    a = [f'<rect width="{w}" height="226" fill="url(#sky)"/>' if sky else ""]
    for i, (y, d, sc) in enumerate([(34, 38, 1), (84, 52, .7), (58, 45, .5)]):
        start = f'begin="-{i*15+8}s"'
        a.append(f'<g>{move(f"{-120-i*90} {y};{w+60} {y}", d, more=start)}<path transform="scale({sc})" '
                 f'd="M0 24h110v-10h-20v-10h-40v8h-30v6h-20z" fill="#fff" opacity=".35"/></g>')
    k = w / 462
    hill = lambda pts, col: a.append(f'<path d="M0 226' + "".join(f"L{x*k:.0f} {y}" for x, y in pts) + f'V226z" fill="{col}"/>')
    hill([(0, 190), (40, 176), (90, 182), (134, 152), (172, 166), (218, 132), (278, 162), (328, 152), (382, 178), (462, 170)], "#1F6B4F")
    hill([(0, 208), (70, 198), (160, 206), (240, 190), (340, 206), (462, 196)], "#134A3A")
    for i in range(round(8 * k)):
        x = round((i + .5) * 57 + (i * 37 % 23))
        a.append(f'<path d="M{x} 212h4v-8h8l-6-9h4l-8-13-8 13h4l-6 9h8z" fill="#0B3328"/>')
    a.append(f'<g>{move(f"-120 26;{w+58} 14", 11)}{PLANE}</g>')
    for i, x in enumerate(drops):
        q = min(.8, max(.06, (x + 90) / (w + 178)))
        a.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{q:.3f};{q+.02:.3f};.94;1" dur="11s" {LOOP}/>'
                 f'<g><animateTransform attributeName="transform" type="translate" values="{x} 34;{x} 34;{x+18} 176;{x+18} 176" '
                 f'keyTimes="0;{q:.3f};.92;1" dur="11s" {LOOP}/><g>{move("-7;7;-7", round(2.4+i*.3, 1), "rotate")}{canopy(CHUTES[i % 5])}'
                 f'<path d="M-3 22h6v8h-6zM-3 30h2v6h-2zM1 30h2v6h-2z" fill="#1B2338"/></g></g></g>')
    if minimap:
        a.append(f'<g transform="translate({w-86} 14)">{zone_map()}</g>')
    return "".join(a)


def zone_map():
    return ('<rect width="72" height="72" fill="#0C0718" fill-opacity=".8" stroke="#fff" stroke-opacity=".6"/>'
            '<path d="M10 50l8-28 20-10 22 12 4 24-20 14-22-2z" fill="#1F6B4F"/>'
            f'<circle cx="38" cy="38" r="32" fill="none" stroke="#fff" stroke-width="2"><animate attributeName="r" '
            f'values="32;32;21;21;11;11;32" keyTimes="0;.15;.35;.5;.7;.92;1" dur="11s" {LOOP}/></circle>'
            f'<circle cx="38" cy="38" r="3" fill="#FFD23F"><animate attributeName="r" values="3;5;3" dur="1s" {LOOP}/></circle>')


def gps_map():
    return ('<rect width="72" height="72" fill="#0C0718" fill-opacity=".85" stroke="#fff" stroke-opacity=".6"/>'
            '<path d="M18 0v72M44 0v72M0 22h72M0 52h72" stroke="#5B4A94" stroke-width="4"/>'
            f'<path d="M18 72V52H44V22H72" fill="none" stroke="#9DFF3C" stroke-width="3" stroke-dasharray="6 4"><animate '
            f'attributeName="stroke-dashoffset" values="20;0" dur="1s" {LOOP}/></path><circle r="4" fill="#fff"><animateMotion '
            f'path="M18 72V52H44V22H72" dur="9s" {LOOP}/></circle>')


def city(w, minimap=True, sky=True, drive=None):
    a, b = drive or (120, 190)
    return ((f'<rect width="{w}" height="226" fill="url(#night)"/>' if sky else "")
            + '<circle cx="96" cy="48" r="20" fill="#F5F0FF" opacity=".9"/>' + skyline(w) + road(w)
            + f'<g>{move(f"{a} 160;{b} 160;{(a+b)//2} 160;{a} 160", 9)}{car()}</g>'
            + (f'<g transform="translate({w-86} 14)">{gps_map()}</g>' if minimap else ""))
