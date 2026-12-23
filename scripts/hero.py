#!/usr/bin/env python3
"""Draws the hero (dark.svg / light.svg). Edit the text below and run: python3 scripts/hero.py"""
import os
from html import escape as esc

import scenes
from pixel import DATA, THEMES, frame, px, sprite

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MONO = "ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace"
CW = .602
ROLES = ["AI Application Developer", "Python Backend Developer", "AI/ML Developer", "Gamer"]
SHEET = [("GUILD", "Baking AI · Web Developer"), ("BASE", "Gurugram, India · Remote / Relocate"),
         ("PLAYTIME", "1.5+ years · web, fintech APIs, AI/ML"), ("TRAINING", "B.Tech CSE (AI & ML) · GLA University"),
         ("SPECIAL", "RAG · LLM apps · AI agents · REST APIs")]
LOADOUT = [["Python", "FastAPI", "RAG", "ChromaDB", "OpenAI", "Groq", "Docker"],
           ["React", "TypeScript", "PostgreSQL", "TensorFlow", "scikit-learn"]]
QUESTS = [("Ask & Ace", "PDF Q&A with page-level citations"), ("SummaBrowse", "OCR and document summariser"),
          ("OmniCompare", "Price comparison across Indian stores"), ("Agenda Hub", "Zoom, Meet and Teams in one scheduler")]
LABEL = ("Gamer-style profile of Ankit Verma, AI Application Developer. Web Developer at Baking AI, Gurugram, India, open to "
         "remote work and relocation. Focus: RAG, LLM apps, AI agents and REST APIs. Projects: Ask & Ace, SummaBrowse, "
         "OmniCompare, Agenda Hub.")
LOOP = 'repeatCount="indefinite"'


def reveal(at, d=.4):
    # starts at 0 and holds, so viewers without animation still see everything
    e = at + d
    return f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{at/e:.3f};1" dur="{e:.2f}s" fill="freeze"/>'


def gamepad(x, y, t):
    c1, c2 = t["accent"], t["accent2"]
    b = (f'<path d="M34 12h92c18 0 28 12 31 32l5 28c3 20-17 26-28 12l-12-15H38L26 84C15 98-5 92-2 72l5-28C6 24 16 12 34 12z" '
         f'fill="{t["panel"]}" stroke="{c1}" stroke-width="2.5"/>'
         f'<path d="M36 28h10v10h10v10H46v10H36V48H26V38h10z" fill="{c1}"/><path d="M70 40h8M84 40h8" stroke="{t["muted"]}" stroke-width="4"/>')
    for i, (bx, by, col) in enumerate([(120, 31, t["gold"]), (133, 43, c2), (120, 55, t["good"]), (107, 43, c1)]):
        b += (f'<circle cx="{bx}" cy="{by}" r="6" fill="{col}"><animate attributeName="r" values="6;6;8.5;6;6" '
              f'keyTimes="0;{i*.2+.05:.2f};{i*.2+.1:.2f};{i*.2+.18:.2f};1" dur="3.2s" {LOOP}/></circle>')
    return (f'<g transform="translate({x} {y})"><g>{b}<animateTransform attributeName="transform" type="rotate" '
            f'values="-4 80 48;4 80 48;-4 80 48" dur="5s" {LOOP}/></g></g>')


def tag(s):
    w = len(s) * 13 + 24
    return f'<rect x="32" y="690" width="{w}" height="28" fill="#0C0718" fill-opacity=".8"/>' + px(44, 698, s, 13, "#FFD23F")


def compass(cx, w, t):
    names = {0: "N", 3: "NE", 6: "E", 9: "SE", 12: "S", 15: "SW", 18: "W", 21: "NW"}
    step, ticks = 46, ""
    for i in range(24 + w // 46 + 2):
        k = i % 24
        ticks += (f'<path d="M{i*step} 14v{8 if k in names else 5}" stroke="{t["muted"]}" stroke-width="1.5"/>'
                  f'<text x="{i*step}" y="37" font-size="{14 if k in names else 11}" font-weight="{700 if k in names else 400}" '
                  f'fill="{t["text"] if k in names else t["muted"]}" text-anchor="middle">{names.get(k, k*15)}</text>')
    return (f'<clipPath id="cp"><rect x="{cx-w/2}" y="9" width="{w}" height="40"/></clipPath><g clip-path="url(#cp)"><g '
            f'transform="translate({cx-w/2} 0)"><g>{ticks}<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{-24*step} 0" dur="70s" {LOOP}/></g></g></g><path d="M{cx-6} 9h12l-6 8z" fill="{t["gold"]}"/>')


def build(mode):
    t = THEMES[mode]
    dark = mode == "dark"
    o = []
    A = o.append

    def tx(x, y, s, size=14, fill=None, w=400, anchor="start", extra=""):
        return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill or t["text"]}" font-weight="{w}" '
                f'text-anchor="{anchor}"{extra}>{esc(s)}</text>')

    A(f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="740" viewBox="0 0 1180 740" role="img" '
      f'aria-label="{esc(LABEL)}" font-family="{MONO}"><title>Ankit Verma: player profile</title><defs>')
    A(scenes.DEFS)
    A(f'<linearGradient id="ac" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1180" y2="0" spreadMethod="repeat">'
      + "".join(f'<stop offset="{i/4}" stop-color="{c}"/>' for i, c in enumerate(
          [t["accent"], t["accent2"], t["gold"], t["accent2"], t["accent"]]))
      + f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;1180 0" dur="12s" {LOOP}/></linearGradient>')
    art = ["#5CEEFF", "#B5A8FF", "#FF85DE"] if dark else ["#155E75", "#4C1D95", "#9D174D"]
    A('<linearGradient id="art" gradientUnits="userSpaceOnUse" x1="0" y1="100" x2="120" y2="440" spreadMethod="reflect">'
      + "".join(f'<stop offset="{i/2}" stop-color="{c}"/>' for i, c in enumerate(art))
      + f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;0 760" dur="30s" {LOOP}/></linearGradient>')
    A(f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>'
      f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity=".25"/></linearGradient>')
    A('<linearGradient id="fv" x1="0" y1="0" x2="0" y2="1"><stop offset=".88" stop-color="#fff"/><stop offset="1" '
      'stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="fm" maskUnits="userSpaceOnUse" x="32" y="96" width="436" '
      'height="380"><rect x="32" y="96" width="436" height="380" fill="url(#fv)"/></mask>')
    A(f'<pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 .5H4" stroke="{t["accent"]}" '
      f'stroke-opacity=".05"/></pattern><clipPath id="fr"><path d="M30 8H1172V710L1150 732H8V30Z"/></clipPath>'
      f'<clipPath id="lp"><rect x="33" y="66" width="434" height="518"/></clipPath></defs>')

    # backdrop: daytime island drop and night city drive take turns
    day = (f'<rect width="1180" height="740" fill="url(#sky)"/><g transform="translate(8 506)">'
           f'{scenes.island(1164, (90, 330, 560, 800, 980), minimap=False, sky=False)}</g>'
           f'<g transform="translate(1076 632) scale(1.15)">{scenes.zone_map()}</g>' + tag("BATTLE ROYALE"))
    night = (f'<rect width="1180" height="740" fill="url(#night)"/><g transform="translate(8 506)">'
             f'{scenes.city(1164, minimap=False, sky=False, drive=(330, 640))}</g>'
             f'<g transform="translate(1076 632) scale(1.15)">{scenes.gps_map()}</g>' + tag("OPEN WORLD"))
    A(f'<g clip-path="url(#fr)">{day}<g>{night}<animate attributeName="opacity" values="0;0;1;1;0" '
      f'keyTimes="0;.46;.5;.96;1" dur="24s" {LOOP}/></g>')

    # top HUD bar
    A(f'<rect x="8" y="8" width="1164" height="42" fill="{t["bg"]}" fill-opacity=".94"/><path d="M8 50H1172" stroke="{t["line"]}"/>')
    A(px(40, 22, "PLAYER 1", 14, t["accent"]))
    for i in range(3):
        A(f'<g>{sprite("heart", 172 + i*26, 21, 2, t["accent2"])}<animate attributeName="opacity" values="1;.45;1" '
          f'dur="1.6s" begin="{i*.2}s" {LOOP}/></g>')
    A(compass(582, 560, t))
    A(f'<circle cx="926" cy="29" r="4.5" fill="{t["good"]}"><animate attributeName="opacity" values="1;.3;1" dur="2s" {LOOP}/></circle>')
    A(px(1140, 23, "OPEN TO REMOTE", 14, t["good"], "end"))

    A(frame(32, 65, 436, 520, t, 18, t["bg"], opacity=.95) + frame(484, 65, 664, 520, t, 18, t["bg"], opacity=.95))

    # portrait
    A('<g clip-path="url(#lp)"><rect x="33" y="66" width="434" height="518" fill="url(#lines)"/>')
    A(px(250, 80, "SELECT PLAYER", 12, t["accent2"], "middle"))
    A(f'<g mask="url(#fm)"><g fill="url(#art)" font-size="5" font-weight="700" aria-hidden="true"><animateTransform '
      f'attributeName="transform" type="translate" values="0 0;0 -3;0 0" dur="4s" {LOOP}/>')
    cw, rh = 396 / 132, 367.2 / 72
    for r, row in enumerate(DATA["portrait"][mode]):
        s = row.strip()
        if s:
            i = row.index(s[0])
            A(f'<text x="{52+i*cw:.0f}" y="{104+(r+.8)*rh:.1f}" textLength="{len(s)*cw:.0f}">'
              f'{esc(s.replace(" ", chr(160)))}{reveal(.2+r*.018, .2)}</text>')
    A('</g></g>')
    A(f'<rect x="33" y="60" width="434" height="36" fill="url(#scan)"><animateTransform attributeName="transform" type="translate" '
      f'values="0 0;0 400" dur="5s" {LOOP}/></rect></g>')
    # target lock brackets
    A(f'<g fill="none" stroke="{t["accent"]}" stroke-width="2.5"><path d="M72 146V116H102M398 116H428V146M428 430V460H398M102 460H72V430"/>'
      f'<animate attributeName="opacity" values="1;.35;1" dur="1.8s" {LOOP}/></g>')
    A(f'<path d="M56 486.5H444" stroke="{t["line"]}"/>')
    A(px(250, 500, "CLASS: AI ENGINEER", 14, t["accent"], "middle"))
    A(tx(250, 536, "LLM apps, shipped end to end", 15, w=600, anchor="middle"))
    A(f'<g>{px(250, 554, "PRESS START", 16, t["gold"], "middle")}<animate attributeName="opacity" values="1;1;0;0" '
      f'keyTimes="0;.6;.61;1" dur="1.3s" {LOOP}/></g>')

    # character sheet
    L, R, VX = 508, 1124, 626
    A(f'<g opacity=".8">{px(L+3, 82, "ANKIT", 36, t["accent2"])}{px(L+3, 126, "VERMA", 36, t["accent2"])}<animateTransform '
      f'attributeName="transform" type="translate" values="0 0;0 0;-7 0;4 0;0 0;0 0" keyTimes="0;.8;.82;.84;.86;1" dur="5s" {LOOP}/></g>')
    A(px(L, 79, "ANKIT", 36, t["text"]) + px(L, 123, "VERMA", 36, t["text"]))
    A(gamepad(925, 82, t))
    # typed roles: every glyph has its own x, so the cursor always follows the last visible one
    cyc, step, fs = 16, .05, 18
    adv, seg = fs * CW, cyc / len(ROLES)
    kt, kv = [0.], [L + 22.]
    A(f'<text x="{L}" y="193" font-size="{fs}" font-weight="700" fill="{t["gold"]}">&gt;</text>')
    for ri, role in enumerate(ROLES):
        s0, end = ri * seg, ri * seg + seg - .45
        f = lambda v: f"{v/cyc:.4f}"
        A(f'<g opacity="{int(ri == 0)}" fill="{t["accent"]}" font-size="{fs}" font-weight="700">')
        if ri == 0:
            A(f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{f(end)};{f(end+.3)};1" dur="{cyc}s" {LOOP}/>')
        else:
            A(f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{f(s0-.01)};{f(s0)};{f(end)};{f(end+.3)};1" dur="{cyc}s" {LOOP}/>')
        for i, ch in enumerate(role):
            at = s0 + .15 + i * step
            kt.append(at / cyc)
            kv.append(L + 22 + (i + 1) * adv)
            if ch != " ":
                A(f'<text x="{L+22+i*adv:.1f}" y="193">{esc(ch)}<animate attributeName="opacity" calcMode="discrete" values="0;1" '
                  f'keyTimes="0;{f(at)}" dur="{cyc}s" {LOOP}/></text>')
        A('</g>')
        if ri < len(ROLES) - 1:
            kt.append((end + .3) / cyc)
            kv.append(L + 22.)
    A(f'<rect x="{L+24+len(ROLES[0])*adv:.1f}" y="178" width="10" height="19" fill="{t["accent"]}"><animate attributeName="x" '
      f'calcMode="discrete" values="{";".join(f"{v+2:.1f}" for v in kv)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" '
      f'dur="{cyc}s" {LOOP}/></rect>')
    y = 226
    for i, (k, v) in enumerate(SHEET):
        A(f'<g>{reveal(.8+i*.12)}{px(VX-16, y-10, k, 11, t["accent2"], "end")}{tx(VX, y, v, 15)}</g>')
        y += 24

    def head(y, s, at):
        A(f'<g>{reveal(at)}{px(L, y, s, 12, t["gold"])}<path d="M{L+len(s)*12+12} {y+5}H{R}" stroke="{t["line"]}"/></g>')
    head(344, "LOADOUT", 1.4)
    y, k = 364, 0
    for row in LOADOUT:
        ws = [len(s) * 13 * CW for s in row]
        pad = (R - L - 8 * (len(row) - 1) - sum(ws)) / len(row)
        x = L
        for s, w0 in zip(row, ws):
            w = w0 + pad
            d = f"M{x+7:.1f} {y}H{x+w:.1f}V{y+21}L{x+w-7:.1f} {y+28}H{x:.1f}V{y+7}Z"
            A(f'<g>{reveal(1.5+k*.06, .3)}<path d="{d}" fill="{t["chip"]}" stroke="url(#ac)" stroke-width="1.3"/>'
              f'<path d="{d}" fill="{t["accent"]}" opacity="0"><animate attributeName="opacity" values="0;0;.35;0;0" '
              f'keyTimes="0;{k/13:.3f};{k/13+.03:.3f};{k/13+.08:.3f};1" dur="6s" {LOOP}/></path>'
              f'{tx(f"{x+w/2:.1f}", y+18.5, s, 13, anchor="middle")}</g>')
            x += w + 8
            k += 1
        y += 35
    head(446, "SUPPLY DROPS", 2.2)
    y = 480
    for i, (a, b) in enumerate(QUESTS):
        A(f'<g>{reveal(2.3+i*.1)}{tx(VX-16, y, a, 14, w=700, anchor="end")}{tx(VX, y, b, 14, t["muted"])}</g>')
        y += 21
    A(f'<path d="M{L} 554.5H{R}" stroke="{t["line"]}"/>' + tx(L, 573, "github/ankit2003A", 12, t["muted"])
      + tx(744, 573, "in/ankit-verma01", 12, t["muted"], anchor="middle")
      + tx(R-14, 573, "ankit-portfolio-frontend.onrender.com", 12, t["muted"], anchor="end"))
    A('</g><path d="M30 8.75H1171.25V710L1150 731.25H8.75V30Z" fill="none" stroke="url(#ac)" stroke-width="2.5"/></svg>')
    with open(os.path.join(ROOT, f"{mode}.svg"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(o))


if __name__ == "__main__":
    for m in THEMES:
        build(m)
