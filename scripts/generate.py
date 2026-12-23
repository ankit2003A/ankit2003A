#!/usr/bin/env python3
"""Draws the profile panels for github.com/ankit2003A in dark and light themes.

experience  – work history timeline (static, from resume)
project-*   – one card per featured project (static)
skills      – grouped skill chips (static)
pipeline    – Ask & Ace architecture (static)
social-*    – animated link buttons (static)
orbit       – tech stack orbiting the core (static)
games       – animated scenes for the games I play (static)
graphs      – weekly contribution line + language donut (refreshed daily)
stats       – real public GitHub activity from the GraphQL API (refreshed daily)

Standard library only. Run with --sample to preview without a token.
"""
import base64
import json
import os
import sys
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape

from pixel import THEMES, frame, px, sprite

USER = os.environ.get("GH_USER", "ankit2003A")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

PROJECTS = [
    ("ask", "Ask &amp; Ace", "AI study assistant · RAG",
     ["Answers questions from your PDFs with page-level citations and", "refuses to go beyond the document. Generates practice tests,",
      "marks them server-side and links each mistake to its page."],
     ["FastAPI", "React", "ChromaDB", "Groq", "Docker"], "ask-and-ace.onrender.com"),
    ("summa", "SummaBrowse", "AI document summariser · OCR",
     ["Extracts text from PDFs and scanned images with Tesseract OCR,", "then summarises it. Handles PDFs, scans and transcripts in a",
      "single workflow; containerised and deployed on Render."],
     ["Flask", "Tesseract OCR", "NLP", "Docker"], "summabrowse.onrender.com"),
    ("agenda", "Agenda Hub", "Unified meeting scheduler",
     ["One interface to schedule and manage meetings across Zoom,", "Google Meet and Microsoft Teams, with a Node.js/Express",
      "backend and Firebase."],
     ["TypeScript", "Node.js", "Express", "Firebase"], "agenda-hub.vercel.app"),
    ("omni", "OmniCompare", "Price comparison engine",
     ["Finds the same product across India's biggest online stores", "and compares live prices and delivery, so you can see the",
      "cheapest and fastest option in one search."],
     ["Python", "Vercel"], "omni-compare.vercel.app"),
]

SKILLS = [
    ("Generative AI", ["OpenAI", "Groq", "RAG", "Embeddings", "ChromaDB", "Prompt engineering", "AI agents"]),
    ("Backend & APIs", ["Python", "FastAPI", "Flask", "REST", "SOAP", "WebSockets", "JWT / OAuth", "pytest"]),
    ("Machine learning", ["scikit-learn", "TensorFlow", "CNNs", "NLP", "Computer vision", "Tesseract OCR"]),
    ("Data", ["PostgreSQL", "MySQL", "SQLite", "MongoDB", "Firebase"]),
    ("Delivery & web", ["Docker", "Render", "Vercel", "GitHub Actions", "React", "TypeScript", "Node.js"]),
]

EXPERIENCE = [
    ("Jun 2026 – Present", "Web Developer", "Baking AI · AI marketing agency · Remote",
     "Builds client websites; runs bakingai.com, its SEO, domain and hosting migrations."),
    ("Jun 2025 – Oct 2025", "Python Developer", "Distinct Infotech Solutions · Kochi",
     "Python integration logic for 30+ bank and money-exchange APIs; REST/SOAP testing."),
    ("Nov 2023 – Jul 2024", "Freelance AI/ML Developer", "Remote",
     "Delivered 7+ AI/ML projects in predictive analytics, NLP and computer vision."),
]

QUERY = """
query($login:String!){
  user(login:$login){
    repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
      totalCount
      nodes{ primaryLanguage{name color} }
    }
    contributionsCollection{
      contributionCalendar{ totalContributions weeks{contributionDays{date contributionCount}} }
    }
  }
}"""


# ------------------------------------------------------------------ data
def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise RuntimeError(body["errors"])
    return body["data"]["user"]


def sample():
    langs = [("Python", "#3572A5")] * 9 + [("Jupyter Notebook", "#DA5B0B")] * 7 + \
            [("TypeScript", "#3178c6")] * 3 + [("JavaScript", "#f1e05a")] * 4 + [("HTML", "#e34c26")] * 3
    return {"repositories": {"totalCount": 27, "nodes": [{"primaryLanguage": {"name": n, "color": c}}
                                                         for n, c in langs]},
            "contributionsCollection": {"contributionCalendar": {
                "totalContributions": 95,
                "weeks": [{"contributionDays": [{"date": str(date(2025, 12, 21) + timedelta(i * 7 + d)),
                                          "contributionCount": (i * 7 + d) % 11 // 9 * (i % 9)}
                                                for d in range(7)]} for i in range(53)]}}}


# --------------------------------------------------------------- helpers
def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img"><defs>{defs}</defs>{body}</svg>\n')


def card(w, h, t):
    return frame(1.5, 1.5, w - 3, h - 3, t)


def grad(t):
    return (f'<linearGradient id="grad" x1="0" x2="1"><stop offset="0" stop-color="{t["accent"]}"/>'
            f'<stop offset="1" stop-color="{t["accent2"]}"/>{shimmer()}</linearGradient>')


def text(x, y, s, t, size=14, weight=400, color=None, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color or t["text"]}" text-anchor="{anchor}">{s}</text>')


def chips(x, y, items, t, max_x, size=12, gap=8, h=24):
    out = []
    cx, cy = x, y
    for it in items:
        w = len(it) * size * 0.6 + 22
        if cx + w > max_x:
            cx, cy = x, cy + h + gap
        out.append(f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="{h}" rx="3" fill="{t["chip"]}" stroke="{t["line"]}"/>'
                   f'<text x="{cx + w/2:.1f}" y="{cy + h/2 + size*0.36:.1f}" font-family="{SANS}" '
                   f'font-size="{size}" font-weight="500" fill="{t["chiptext"]}" text-anchor="middle">'
                   f'{escape(it)}</text>')
        cx += w + gap
    return "".join(out), cy + h


def fade(inner, begin, dur=0.6, dy=8):
    """Fade-and-rise entrance; ends fully visible."""
    return (f'<g opacity="0" transform="translate(0 {dy})">'
            f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" '
            f'begin="{begin:.2f}s" dur="{dur}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" '
            f'keyTimes="0;1"/>{inner}</g>')


def shimmer():
    return ('<animate attributeName="x1" values="0;-1;0" dur="10s" repeatCount="indefinite"/>'
            '<animate attributeName="x2" values="1;2;1" dur="10s" repeatCount="indefinite"/>')


def shot(key):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots", f"{key}.jpg")
    with open(path, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------- panels
def experience(t):
    W = 1000
    row = 92
    H = 56 + row * len(EXPERIENCE)
    b = [card(W, H, t), px(30, 24, "CAMPAIGN LOG", 14, t["accent2"])]
    x_line = 210
    b.append(f'<line x1="{x_line}" y1="62" x2="{x_line}" y2="{H-30}" stroke="{t["line"]}" stroke-width="2"/>')
    y = 78
    for i, (period, role, org, desc) in enumerate(EXPERIENCE):
        col = t["accent"] if i == 0 else t["muted"]
        if i == 0:
            b.append(f'<circle cx="{x_line}" cy="{y}" r="7" fill="none" stroke="{t["accent"]}" stroke-width="2">'
                     f'<animate attributeName="r" values="7;15" dur="2s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values=".7;0" dur="2s" repeatCount="indefinite"/></circle>')
        g = (px(30, y - 14, f"MISSION {len(EXPERIENCE)-i}", 10, t["good"] if i == 0 else t["muted"]) +
             text(30, y + 16, period, t, 13, 500, t["muted"]) +
             f'<circle cx="{x_line}" cy="{y}" r="7" fill="{t["bg"]}" stroke="{col}" stroke-width="2.5"/>' +
             (f'<circle cx="{x_line}" cy="{y}" r="3" fill="{t["accent"]}"/>' if i == 0 else "") +
             text(236, y + 5, escape(role), t, 16, 600) +
             text(236, y + 27, escape(org), t, 13, 400, t["accent"]) +
             px(970, y - 6, "ACTIVE" if i == 0 else "CLEARED", 10, t["good"] if i == 0 else t["gold"], "end") +
             text(236, y + 48, escape(desc), t, 13, 400, t["muted"]))
        b.append(fade(g, 0.15 + i * 0.25))
        y += row
    return svg(W, H, "".join(b))


def project(p, t):
    key, name, kind, lines, stack, url = p
    W, H = 490, 480
    fx, fy, fw = 16, 16, W - 32
    ih = round(fw * 493 / 880)
    b = [card(W, H, t),
         f'<clipPath id="win"><rect x="{fx}" y="{fy}" width="{fw}" height="{ih + 30}" rx="9"/></clipPath>',
         f'<g clip-path="url(#win)">'
         f'<rect x="{fx}" y="{fy}" width="{fw}" height="30" fill="{t["panel"]}"/>'
         f'<image x="{fx}" y="{fy + 30}" width="{fw}" height="{ih}" href="{shot(key)}" '
         f'preserveAspectRatio="xMidYMin slice"/></g>',
         f'<rect x="{fx}" y="{fy}" width="{fw}" height="{ih + 30}" rx="9" fill="none" stroke="{t["line"]}"/>',
         f'<circle cx="{fx+16}" cy="{fy+15}" r="4.5" fill="#ff5f57"/><circle cx="{fx+31}" cy="{fy+15}" r="4.5" '
         f'fill="#febc2e"/><circle cx="{fx+46}" cy="{fy+15}" r="4.5" fill="#28c840"/>',
         f'<rect x="{fx+70}" y="{fy+6}" width="{fw-140}" height="18" rx="9" fill="{t["bg"]}" stroke="{t["line"]}"/>',
         f'<circle cx="{fx+84}" cy="{fy+15}" r="3.5" fill="#2da44e">'
         f'<animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>',
         text(fx + 94, fy + 19, url, t, 11, 400, t["muted"])]
    ty = fy + ih + 30 + 34
    q = [k[0] for k in PROJECTS].index(key) + 1
    body = [px(W - 26, ty - 13, f"QUEST {q}", 11, t["gold"], "end"), text(24, ty, name, t, 19, 700), text(24, ty + 22, kind, t, 13, 500, t["accent"])]
    for i, ln in enumerate(lines):
        body.append(text(24, ty + 50 + i * 20, escape(ln), t, 13.5, 400, t["muted"]))
    chip_svg, _ = chips(24, ty + 108, stack, t, W - 24, 11.5, 6, 22)
    body.append(chip_svg)
    b.append(fade("".join(body), 0.2))
    return svg(W, H, "".join(b))


def skills(t):
    W = 1000
    body = [px(30, 24, "SKILL TREE", 14, t["accent2"])]
    y = 62
    for i, (label, items) in enumerate(SKILLS):
        chip_svg, bottom = chips(190, y, items, t, W - 30, 12.5, 8, 26)
        body.append(fade(text(30, y + 18, escape(label), t, 13, 600, t["muted"]) + chip_svg, 0.1 + i * 0.15))
        y = bottom + 14
    H = y + 12
    return svg(W, H, card(W, H, t) + "".join(body))


def pipeline(t):
    W, H = 1000, 190
    steps = [("Document", "uploaded PDF"), ("Parsing", "text + chunking"), ("Embedding", "vectorise"),
             ("Retrieval", "ChromaDB"), ("Generation", "LLM via Groq"), ("Answer", "with page citation")]
    b = [card(W, H, t), px(30, 24, "COMBO MOVE", 14, t["accent2"]), text(196, 36, "how Ask &amp; Ace answers a question (RAG pipeline)", t, 14, 500, t["muted"])]
    bw, bh, y = 136, 62, 62
    gap = (W - 60 - bw * len(steps)) / (len(steps) - 1)
    for i, (name, sub) in enumerate(steps):
        x = 30 + i * (bw + gap)
        stroke = t["accent"] if i in (0, len(steps) - 1) else t["line"]
        k = i / len(steps)
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="{t["panel"]}" '
                 f'stroke="{stroke}"/>'
                 f'<rect x="{x:.1f}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="none" '
                 f'stroke="{t["accent"]}" stroke-width="2" opacity="0"><animate attributeName="opacity" '
                 f'values="0;0;1;0;0" keyTimes="0;{k:.3f};{k+0.06:.3f};{k+0.16:.3f};1" dur="6s" '
                 f'repeatCount="indefinite"/></rect>')
        b.append(text(f"{x+bw/2:.1f}", y + 27, name, t, 15, 600, anchor="middle"))
        b.append(text(f"{x+bw/2:.1f}", y + 47, sub, t, 12, 400, t["muted"], "middle"))
        if i < len(steps) - 1:
            ax, bx = x + bw + 6, x + bw + gap - 6
            b.append(f'<line x1="{ax:.1f}" y1="{y+bh/2}" x2="{bx-6:.1f}" y2="{y+bh/2}" stroke="{t["accent"]}" '
                     f'stroke-width="1.5" stroke-dasharray="4 4"><animate attributeName="stroke-dashoffset" from="16" '
                     f'to="0" dur="1s" repeatCount="indefinite"/></line><path d="M{bx-7:.1f},{y+bh/2-4} L{bx:.1f},{y+bh/2} '
                     f'L{bx-7:.1f},{y+bh/2+4} Z" fill="{t["accent"]}"/>')
    b.append(text(30, 166, "143-page PDF indexed in about 6 seconds  ·  answers restricted to the source "
                  "document  ·  131 automated tests  ·  FastAPI, React, Docker", t, 13, 400, t["muted"]))
    return svg(W, H, "".join(b))


def shooter(weeks, hx, hy, cell, gap, W, t):
    """A ship sweeps under the grid and blasts every active day; the days respawn right after."""
    LAP, pitch = 18, cell + gap
    left, right = hx + cell / 2, hx + (len(weeks) - 1) * pitch + cell / 2
    base = hy + 7 * pitch + 14
    at = lambda x: .05 + .85 * (x - left) / (right - left)          # share of the lap when the ship is under x
    hits = [(c["contributionCount"], wi, di) for wi, w in enumerate(weeks)
            for di, c in enumerate(w["contributionDays"]) if c["contributionCount"]]
    hits = sorted(sorted(hits, reverse=True)[:80], key=lambda h: (h[1], -h[2]))
    out, column = [], Counter()
    for n, wi, di in hits:
        x, y = hx + wi * pitch, hy + di * pitch
        k = at(x + cell / 2) + column[wi] * .008
        column[wi] += 1
        key = lambda *v: ";".join(f"{q:.4f}" for q in v)
        loop = f'dur="{LAP}s" repeatCount="indefinite"'
        out.append(f'<rect x="{x+cell/2-1.5:.1f}" y="{y+cell:.1f}" width="3" height="{base-y-cell:.1f}" fill="{t["good"]}" '
                   f'opacity="0"><animate attributeName="opacity" values="0;0;1;0;0" '
                   f'keyTimes="{key(0, k-.004, k, k+.008, 1)}" {loop}/></rect>'
                   f'<rect x="{x-.5:.1f}" y="{y-.5:.1f}" width="{cell+1}" height="{cell+1}" fill="{t["bg"]}" opacity="0"><animate '
                   f'attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="{key(0, k+.004, k+.05)}" {loop}/></rect>'
                   f'<g opacity="0">' + sprite("star", x - 2, y - 1, 2, t["gold"]) + f'<animate attributeName="opacity" '
                   f'values="0;0;1;0;0" keyTimes="{key(0, k, k+.004, k+.022, 1)}" {loop}/></g>')
    ship = sprite("ship", -13.5, 0, 3, t["accent"]) + (
        f'<path d="M-3 24h6l-3 10z" fill="{t["gold"]}"><animate attributeName="opacity" values="1;.3;1" dur=".3s" '
        f'repeatCount="indefinite"/></path>')
    out.append(f'<g transform="translate({W/2} {base:.1f})">{ship}<animateTransform attributeName="transform" type="translate" '
               f'values="{left:.1f} {base:.1f};{left:.1f} {base:.1f};{right:.1f} {base:.1f};{left:.1f} {base:.1f}" '
               f'keyTimes="0;.05;.9;1" dur="{LAP}s" repeatCount="indefinite"/></g>')
    return "".join(out)


ACHIEVEMENTS = [
    ("trophy", "Innovative Bharat 2.0", "Winner, national innovation competition, 2024"),
    ("star", "Smart India Hackathon", "Lead coordinator for 30+ participants, 2024"),
    ("cap", "B.Tech CSE (AI & ML)", "GLA University, Mathura, 2021 to 2025"),
    ("scroll", "Google Data Analytics", "Professional Certificate, Coursera"),
    ("crown", "Club Literario", "President, 20+ events, membership grew 3x"),
    ("plug", "Integration master", "30+ bank and money-exchange APIs"),
]


def games(t):
    """Two original animated scenes for the genres I play; game names live in the README text."""
    W, H, w, h, loop = 1000, 330, 462, 226, 'repeatCount="indefinite"'
    b = [card(W, H, t), px(30, 24, "MY GAMES", 14, t["accent2"])]
    move = lambda v, d, kind="translate", more="": (f'<animateTransform attributeName="transform" type="{kind}" values="{v}" '
                                                    f'dur="{d}s" {more}{loop}/>')
    # scene 1: air drop onto an island while the safe zone closes in
    a = ['<rect width="462" height="226" fill="url(#sky)"/>']
    for i, (y, d, sc) in enumerate([(34, 38, 1), (84, 52, .7), (58, 45, .5)]):
        a.append(f'<g>{move(f"{-120-i*90} {y};{w+60} {y}", d, more=f"""begin="-{i*15+8}s" """)}<path transform="scale({sc})" '
                 f'd="M0 24h110v-10h-20v-10h-40v8h-30v6h-20z" fill="#fff" opacity=".35"/></g>')
    a.append('<path d="M0 226V190l40-14 50 6 44-30 38 14 46-34 60 30 50-10 54 26 80-8v56z" fill="#1F6B4F"/>'
             '<path d="M0 226v-18l70-10 90 8 80-16 100 16 122-10v30z" fill="#134A3A"/>')
    for x in (30, 78, 126, 214, 268, 330, 392, 436):
        a.append(f'<path d="M{x} 212h4v-8h8l-6-9h4l-8-13-8 13h4l-6 9h8z" fill="#0B3328"/>')
    a.append(f'<g>{move("-120 26;520 14", 11)}<path d="M0 12l14-6h52l10-12h8l-4 14 14 4-14 6H16z" fill="#2B3550"/>'
             f'<path d="M36 12h20l-14 16h-8z" fill="#1B2338"/></g>')
    for i, (x, d) in enumerate([(120, 11), (215, 11), (305, 11)]):
        k = .22 + i * .15
        a.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{k:.2f};{k+.02:.2f};.94;1" dur="{d}s" {loop}/>'
                 f'<g><animateTransform attributeName="transform" type="translate" values="{x} 34;{x} 34;{x+18} 176;{x+18} 176" '
                 f'keyTimes="0;{k:.2f};.92;1" dur="{d}s" {loop}/><g>{move("-7;7;-7", 2.4+i*.3, "rotate")}'
                 f'<path d="M-20 0a20 17 0 0 1 40 0l-7-4-6 4-7-4-7 4-6-4z" fill="{["#FF8A3D", "#FFD23F", "#22E6FF"][i]}"/>'
                 f'<path d="M-19 0L0 24 19 0M-7 0L0 24 7 0" stroke="#fff" stroke-width=".8" fill="none"/>'
                 f'<path d="M-3 22h6v8h-6zM-3 30h2v6h-2zM1 30h2v6h-2z" fill="#1B2338"/></g></g></g>')
    a.append('<g transform="translate(376 14)"><rect width="72" height="72" fill="#0C0718" fill-opacity=".8" stroke="#fff" stroke-opacity=".6"/>'
             '<path d="M10 50l8-28 20-10 22 12 4 24-20 14-22-2z" fill="#1F6B4F"/>'
             f'<circle cx="38" cy="38" r="32" fill="none" stroke="#fff" stroke-width="2"><animate attributeName="r" '
             f'values="32;32;21;21;11;11;32" keyTimes="0;.15;.35;.5;.7;.92;1" dur="11s" {loop}/></circle>'
             f'<circle cx="38" cy="38" r="3" fill="#FFD23F"><animate attributeName="r" values="3;5;3" dur="1s" {loop}/></circle></g>')
    # scene 2: night drive through an endless city
    c = ['<rect width="462" height="226" fill="url(#night)"/><circle cx="96" cy="48" r="20" fill="#F5F0FF" opacity=".9"/>']
    for layer, (seed, base, col, dur, win) in enumerate([(7, 150, "#2B1B57", 40, "#7C5CD6"), (3, 172, "#160D33", 20, "#FFD23F")]):
        tile, x, n = "", 0, seed
        while x < w:
            n = (n * 1103 + 377) % 9973
            bw = min(34 + n % 28, w - x)
            bh = 40 + n % (70 if layer else 95)
            tile += f'<path d="M{x} {base}V{base-bh}h{bw}V{base}z" fill="{col}"/>'
            for wy in range(base - bh + 8, base - 8, 13):
                for wx in range(x + 6, x + bw - 6, 11):
                    n = (n * 1103 + 377) % 9973
                    if n % 3 == 0:
                        tile += f'<path d="M{wx} {wy}h4v5h-4z" fill="{win}" opacity=".8"/>'
            x += bw
        c.append(f'<g>{move(f"0 0;{-w} 0", dur)}{tile}<g transform="translate({w} 0)">{tile}</g></g>')
    c.append('<rect y="172" width="462" height="54" fill="#0E0A1F"/><path d="M0 173h462" stroke="#FF3DCB" stroke-width="2"/>'
             f'<path d="M0 206h520" stroke="#FFD23F" stroke-width="3" stroke-dasharray="26 26"><animate attributeName="stroke-dashoffset" '
             f'values="0;52" dur=".45s" {loop}/></path>')
    wheel = lambda x: (f'<g transform="translate({x} 32)"><circle r="9" fill="#05030C" stroke="#A99CCB" stroke-width="2"/><g>'
                       f'{move("0;360", .5, "rotate")}<path d="M-6 0H6M0-6V6" stroke="#A99CCB" stroke-width="1.5"/></g></g>')
    c.append(f'<g>{move("120 160;190 160;150 160;120 160", 9)}<path d="M118 20l110-14v34z" fill="url(#beam)"/>'
             f'<path d="M0 30V18l22-4L40 2h34l20 13 24 5v12z" fill="#FF3DCB"/><path d="M30 14L43 5h13v9zM60 5h12l13 9H60z" fill="#22E6FF"/>'
             f'<path d="M0 20h5v5H0z" fill="#FF4D4D"/><path d="M112 21h6v5h-6z" fill="#FFF3B0"/>{wheel(24)}{wheel(92)}</g>')
    c.append('<g transform="translate(376 14)"><rect width="72" height="72" fill="#0C0718" fill-opacity=".85" stroke="#fff" stroke-opacity=".6"/>'
             '<path d="M18 0v72M44 0v72M0 22h72M0 52h72" stroke="#5B4A94" stroke-width="4"/>'
             f'<path id="gps" d="M18 72V52H44V22H72" fill="none" stroke="#9DFF3C" stroke-width="3" stroke-dasharray="6 4"><animate '
             f'attributeName="stroke-dashoffset" values="20;0" dur="1s" {loop}/></path><circle r="4" fill="#fff"><animateMotion '
             f'path="M18 72V52H44V22H72" dur="9s" {loop}/></circle></g>')
    for i, (scene, title, sub) in enumerate([(a, "BATTLE ROYALE", "drop in, stay in the zone"), (c, "OPEN WORLD", "night drive, no loading screen")]):
        x = 30 + i * 478
        b.append(f'<g transform="translate({x} 56)"><g clip-path="url(#sc)">{"".join(scene)}</g><rect width="{w}" height="{h}" fill="none" '
                 f'stroke="{t["line"]}" stroke-width="2"/></g>' + px(x, 294, title, 12, t["accent"])
                 + text(x + w, 306, sub, t, 13, 400, t["muted"], "end"))
    lin = lambda i, *cs: (f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">'
                          + "".join(f'<stop offset="{k/(len(cs)-1)}" stop-color="{q}"/>' for k, q in enumerate(cs)) + '</linearGradient>')
    defs = (lin("sky", "#2F6FA8", "#7DB9D9", "#E8D9A8") + lin("night", "#0B0620", "#2A1458", "#6B2A7E")
            + '<linearGradient id="beam"><stop offset="0" stop-color="#FFF3B0" stop-opacity=".6"/><stop offset="1" stop-color="#FFF3B0" '
              'stop-opacity="0"/></linearGradient>' + f'<clipPath id="sc"><rect width="{w}" height="{h}"/></clipPath>')
    return svg(W, H, "".join(b), defs)


def achievements(t):
    W, H = 1000, 330
    b = [card(W, H, t), px(30, 24, "ACHIEVEMENTS UNLOCKED", 14, t["accent2"]),
         px(970, 24, f"{len(ACHIEVEMENTS)}/{len(ACHIEVEMENTS)}", 14, t["gold"], "end")]
    for i, (icon, name, desc) in enumerate(ACHIEVEMENTS):
        x, y = 30 + (i % 2) * 478, 60 + (i // 2) * 84
        k = i / len(ACHIEVEMENTS)
        g = (f'<rect x="{x}" y="{y}" width="462" height="72" fill="{t["panel"]}" stroke="{t["line"]}"/>'
             f'<rect x="{x}" y="{y}" width="462" height="72" fill="none" stroke="{t["gold"]}" stroke-width="2" opacity="0">'
             f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{k:.3f};{k+.05:.3f};{k+.16:.3f};1" dur="9s" '
             f'repeatCount="indefinite"/></rect><rect x="{x+12}" y="{y+12}" width="48" height="48" fill="{t["chip"]}"/>'
             + sprite(icon, x + 18, y + 20, 4, t["gold"]) + text(x + 76, y + 32, escape(name), t, 16, 700)
             + text(x + 76, y + 53, desc, t, 13, 400, t["muted"]))
        b.append(fade(g, .1 + i * .12))
    return svg(W, H, "".join(b))


def stats(user, t):
    W, H = 1000, 350
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    days = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    active = sum(1 for c in days if c)
    peak = max(days + [1])
    b = [card(W, H, t), px(30, 24, "CONTRIBUTION INVADERS", 14, t["accent2"]),
         text(W - 30, 36, f"Updated {datetime.now(timezone.utc).strftime('%d %b %Y')}", t, 12, 400,
              t["muted"], "end")]
    metrics = [(cal["totalContributions"], "contributions, last 12 months"), (active, "active days"),
               (user["repositories"]["totalCount"], "public repositories")]
    mx = 30
    for val, label in metrics:
        b.append(text(mx, 84, val, t, 28, 700))
        b.append(text(mx, 106, label, t, 12, 400, t["muted"]))
        mx += max(130, len(label) * 7 + 30)
    # heatmap, full width
    cell, gap = 14, 3.3
    n = len(weeks)
    hx = (W - (n * (cell + gap) - gap)) / 2
    hy = 136
    for wi, w in enumerate(weeks):
        col = []
        for di, d in enumerate(w["contributionDays"]):
            c = d["contributionCount"]
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / peak))
            col.append(f'<rect x="{hx + wi*(cell+gap):.1f}" y="{hy + di*(cell+gap):.1f}" width="{cell}" '
                       f'height="{cell}" rx="3" fill="{t["heat"][lvl]}"/>')
        b.append(fade("".join(col), 0.4 + wi * 0.025, 0.4, 0))
    b.append(shooter(weeks, hx, hy, cell, gap, W, t))
    ly = hy + 7 * (cell + gap) + 66
    b.append(text(f"{hx:.1f}", ly, "Contributions, last 12 months", t, 11.5, 400, t["muted"]))
    right = hx + n * (cell + gap) - gap
    lx = right - 30 - 5 * (cell + 3)
    b.append(text(f"{lx-6:.1f}", ly, "Less", t, 11.5, 400, t["muted"], "end"))
    for i in range(5):
        b.append(f'<rect x="{lx + i*(cell+3):.1f}" y="{ly-11}" width="{cell}" height="{cell}" rx="3" '
                 f'fill="{t["heat"][i]}"/>')
    b.append(text(f"{right:.1f}", ly, "More", t, 11.5, 400, t["muted"], "end"))
    return svg(W, H, "".join(b))


SOCIAL = [("linkedin", "linkedin", "LinkedIn", "in/ankit-verma01"), ("github", "github", "GitHub", "ankit2003A"),
          ("email", "gmail", "Email", "av2322003@gmail.com"), ("portfolio", None, "Portfolio", "live website")]
GLOBE = ("M12 1a11 11 0 1 0 0 22 11 11 0 0 0 0-22M1 12h22M12 1c-7 6-7 16 0 22M12 1c7 6 7 16 0 22")
ORBITS = [  # (rx, ry, seconds per lap, direction, icons)
    (150, 72, 26, 1, [("python", "Python"), ("fastapi", "FastAPI"), ("openai", "OpenAI")]),
    (290, 130, 44, -1, [("docker", "Docker"), ("react", "React"), ("postgresql", "PostgreSQL"),
                        ("tensorflow", "TensorFlow"), ("typescript", "TypeScript")]),
    (430, 188, 64, 1, [("flask", "Flask"), ("mongodb", "MongoDB"), ("scikitlearn", "scikit-learn"),
                       ("nodedotjs", "Node.js"), ("firebase", "Firebase"), ("github", "GitHub")]),
]
# fixed colour per language, checked for colour-blind separation on both backgrounds
LANG = {"dark": {"Python": "#0891B2", "Jupyter Notebook": "#8B5CF6", "JavaScript": "#D97706",
                 "TypeScript": "#DB2777", "HTML": "#3B82F6"},
        "light": {"Python": "#0891B2", "Jupyter Notebook": "#7C3AED", "JavaScript": "#D97706",
                  "TypeScript": "#DB2777", "HTML": "#2563EB"}}


def icons():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons.json")) as f:
        return json.load(f)


def social(item, t, i):
    key, icon, label, handle = item
    W, H = 236, 64
    ink = f'<path d="{GLOBE}" fill="none" stroke="#fff" stroke-width="1.6"/>' if icon is None else \
          f'<path d="{icons()[icon]}" fill="#fff"/>'
    defs = (f'<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0" spreadMethod="repeat">'
            f'<stop offset="0" stop-color="#A21CAF"/><stop offset=".33" stop-color="#0E7490"/><stop offset=".66" '
            f'stop-color="#6D28D9"/><stop offset="1" stop-color="#A21CAF"/><animateTransform '
            f'attributeName="gradientTransform" type="translate" values="0 0;{W} 0" dur="6s" repeatCount="indefinite"/>'
            f'</linearGradient><linearGradient id="s"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" '
            f'stop-color="{t["accent"]}" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
            f'</linearGradient><clipPath id="c"><rect x="2" y="2" width="{W-4}" height="{H-4}" rx="4"/></clipPath>')
    b = (f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="4" fill="{t["panel"]}" stroke="url(#g)" stroke-width="2"/>'
         f'<g clip-path="url(#c)"><rect x="-90" width="80" height="{H}" fill="url(#s)"><animate attributeName="x" '
         f'values="-90;{W+10};{W+10}" keyTimes="0;.35;1" begin="{i*.4}s" dur="5s" repeatCount="indefinite"/></rect></g>'
         f'<circle cx="34" cy="32" r="19" fill="none" stroke="url(#g)" stroke-width="2"><animate attributeName="r" '
         f'values="19;26" dur="2.4s" begin="{i*.3}s" repeatCount="indefinite"/><animate attributeName="opacity" '
         f'values=".7;0" dur="2.4s" begin="{i*.3}s" repeatCount="indefinite"/></circle>'
         f'<circle cx="34" cy="32" r="19" fill="url(#g)"/><g transform="translate(24 22) scale(.833)">{ink}</g>'
         + text(64, 29, label, t, 16, 700) + text(64, 47, handle, t, 12.5, 400, t["muted"]))
    return svg(W, H, b, defs)


def orbit(t):
    W, H = 1000, 460
    cx, cy = W / 2, 222
    ic = icons()
    defs = (grad(t) + f'<radialGradient id="glow"><stop offset="0" stop-color="{t["accent2"]}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>')
    b = [card(W, H, t), f'<ellipse cx="{cx}" cy="{cy}" rx="330" ry="190" fill="url(#glow)"><animate '
         f'attributeName="opacity" values=".6;1;.6" dur="6s" repeatCount="indefinite"/></ellipse>']
    for rx, ry, dur, way, items in ORBITS:
        path = (f"M{cx+rx},{cy} A{rx},{ry} 0 1 {int(way > 0)} {cx-rx},{cy} "
                f"A{rx},{ry} 0 1 {int(way > 0)} {cx+rx},{cy}")
        b.append(f'<path d="{path}" fill="none" stroke="{t["line"]}" stroke-width="1.2"/>'
                 f'<path d="{path}" fill="none" stroke="url(#grad)" stroke-width="2" stroke-linecap="round" '
                 f'pathLength="100" stroke-dasharray="12 88"><animate attributeName="stroke-dashoffset" '
                 f'values="100;0" dur="{dur/4}s" repeatCount="indefinite"/></path>')
        for k, (key, label) in enumerate(items):
            b.append(f'<g><animateMotion path="{path}" dur="{dur}s" begin="-{dur*k/len(items):.2f}s" '
                     f'repeatCount="indefinite"/><circle r="23" fill="{t["panel"]}" stroke="{t["accent"]}" '
                     f'stroke-opacity=".6" stroke-width="1.5"/><path d="{ic[key]}" fill="{t["text"]}" '
                     f'transform="translate(-11 -11) scale(.917)"/>' + text(0, 38, label, t, 12, 600, anchor="middle") + '</g>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="36" fill="none" stroke="{t["accent"]}"><animate attributeName="r" '
             f'values="36;58" dur="3s" repeatCount="indefinite"/><animate attributeName="opacity" values=".7;0" dur="3s" '
             f'repeatCount="indefinite"/></circle><circle cx="{cx}" cy="{cy}" r="36" fill="{t["panel"]}" '
             f'stroke="url(#grad)" stroke-width="3"/>' + px(cx + 1, cy - 9, "AV", 22, t["accent"], "middle"))
    return svg(W, H, "".join(b), defs)


def graphs(user, t, mode):
    W, H = 1000, 340
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"][-53:]
    vals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    first = [date.fromisoformat(w["contributionDays"][0]["date"]) for w in weeks]
    top = max(vals + [4])
    step = next(s for s in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if top / s <= 4)
    ymax = step * -(-top // step)
    x0, x1, y0, y1 = 58, 610, 288, 78
    gx = [x0 + (x1 - x0) * i / (len(vals) - 1) for i in range(len(vals))]
    gy = [y0 - (y0 - y1) * v / ymax for v in vals]
    # monotone curve: horizontal tangents, so it never dips below zero or overshoots a peak
    line = f"M{gx[0]:.1f},{gy[0]:.1f}"
    for i in range(1, len(vals)):
        m = (gx[i - 1] + gx[i]) / 2
        line += f" C{m:.1f},{gy[i-1]:.1f} {m:.1f},{gy[i]:.1f} {gx[i]:.1f},{gy[i]:.1f}"
    b = [card(W, H, t), px(30, 24, "XP PER WEEK", 14, t["accent2"]), text(208, 36, "1 contribution = 1 XP", t, 13, 400, t["muted"])]
    for v in range(0, ymax + 1, step):
        y = y0 - (y0 - y1) * v / ymax
        b.append(f'<line x1="{x0}" x2="{x1}" y1="{y:.1f}" y2="{y:.1f}" stroke="{t["line"]}" '
                 f'stroke-opacity="{1 if v == 0 else .5}"/>' + text(x0 - 10, f"{y+4:.1f}", v, t, 11.5, 400, t["muted"], "end"))
    seen, last_x = None, -99
    for d, x in zip(first, gx):
        if d.month != seen and d.day <= 7 and x - last_x > 60 and x < x1 - 10:
            b.append(text(f"{x:.1f}", y0 + 20, d.strftime("%b"), t, 11.5, 400, t["muted"], "middle"))
            last_x = x
        seen = d.month
    b.append(f'<path d="{line} L{x1},{y0} L{x0},{y0} Z" fill="url(#area)"/>'
             f'<path d="{line}" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-linejoin="round" '
             f'pathLength="100" stroke-dasharray="100 100"><animate attributeName="stroke-dashoffset" '
             f'values="100;0;0" keyTimes="0;.35;1" dur="12s" repeatCount="indefinite"/></path>'
             f'<circle r="5" fill="{t["accent"]}" stroke="{t["bg"]}" stroke-width="2"><animateMotion path="{line}" '
             f'keyPoints="0;1;1" keyTimes="0;.35;1" calcMode="linear" dur="12s" repeatCount="indefinite"/></circle>')
    pk = max(range(len(vals)), key=lambda i: vals[i])
    if vals[pk]:
        anchor = "end" if gx[pk] > x1 - 90 else "start" if gx[pk] < x0 + 90 else "middle"
        b.append(f'<circle cx="{gx[pk]:.1f}" cy="{gy[pk]:.1f}" r="4" fill="{t["accent2"]}" stroke="{t["bg"]}" stroke-width="2"/>'
                 + text(f"{gx[pk]:.1f}", f"{gy[pk]-11:.1f}", f"Peak: {vals[pk]}, week of {first[pk].day} {first[pk]:%b}",
                        t, 12, 600, anchor=anchor))
    # languages donut
    langs = Counter(r["primaryLanguage"]["name"] for r in user["repositories"]["nodes"] if r["primaryLanguage"])
    total = sum(langs.values()) or 1
    main5 = [(n, c) for n, c in langs.most_common() if n in LANG[mode]]
    rest = total - sum(c for _, c in main5)
    segs = [(n, c, LANG[mode][n]) for n, c in main5] + ([("Other", rest, t["muted"])] if rest > 0 else [])
    b.append(f'<line x1="640" x2="640" y1="24" y2="{H-24}" stroke="{t["line"]}"/>'
             + px(664, 24, "WEAPON OF CHOICE", 14, t["accent2"]) + text(664, 60, "main language by repository", t, 13, 400, t["muted"]))
    cx, cy, r = 742, 196, 58
    circ, pos = 2 * 3.14159265 * r, 0
    for i, (n, c, col) in enumerate(segs):
        ln = circ * c / total
        dash = max(ln - 2, 1)
        b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="22" '
                 f'stroke-dasharray="{dash:.2f} {circ-dash:.2f}" stroke-dashoffset="{-pos:.2f}" '
                 f'transform="rotate(-90 {cx} {cy})"><animate attributeName="stroke-dasharray" '
                 f'values="0 {circ:.2f};{dash:.2f} {circ-dash:.2f};{dash:.2f} {circ-dash:.2f}" keyTimes="0;.12;1" '
                 f'dur="12s" repeatCount="indefinite"/><animate attributeName="stroke-width" values="22;22;28;22;22" '
                 f'keyTimes="0;{.3+i*.1:.2f};{.35+i*.1:.2f};{.4+i*.1:.2f};1" dur="12s" repeatCount="indefinite"/></circle>')
        pos += ln
        y = cy - (len(segs) - 1) * 14 + i * 28
        b.append(f'<rect x="842" y="{y-6}" width="12" height="12" rx="3" fill="{col}"/>'
                 + text(862, y + 5, "Jupyter" if n.startswith("Jupyter") else escape(n), t, 13, 500)
                 + text(970, y + 5, c, t, 13, 700, anchor="end"))
    b.append(text(cx, cy + 5, total, t, 26, 700, anchor="middle") + text(cx, cy + 22, "repos", t, 12, 400, t["muted"], "middle"))
    return svg(W, H, "".join(b), f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" '
               f'stop-color="{t["accent"]}" stop-opacity=".35"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></linearGradient>')


def main():
    user = None if "--sample" in sys.argv else fetch()
    if user is None:
        user = sample()
    for name, t in THEMES.items():
        write(f"experience-{name}.svg", experience(t))
        write(f"skills-{name}.svg", skills(t))
        write(f"pipeline-{name}.svg", pipeline(t))
        write(f"stats-{name}.svg", stats(user, t))
        write(f"graphs-{name}.svg", graphs(user, t, name))
        write(f"orbit-{name}.svg", orbit(t))
        write(f"games-{name}.svg", games(t))
        write(f"achievements-{name}.svg", achievements(t))
        for i, item in enumerate(SOCIAL):
            write(f"social-{item[0]}-{name}.svg", social(item, t, i))
        for p in PROJECTS:
            write(f"project-{p[0]}-{name}.svg", project(p, t))
    print("assets written to", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
