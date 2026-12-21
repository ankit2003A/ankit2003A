#!/usr/bin/env python3
"""Generates the custom SVG panels for github.com/ankit2003A.

Runs daily in GitHub Actions (see .github/workflows/profile.yml).
Static panels (hero, pipeline) are drawn from constants; live panels
(galaxy, dna, log) are drawn from the GitHub GraphQL API.
Standard library only.
"""
import json
import math
import os
import random
import sys
import urllib.request
from datetime import datetime, timezone
from html import escape

USER = os.environ.get("GH_USER", "ankit2003A")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

BG = "#0b0f19"
PANEL = "#111827"
CYAN = "#22d3ee"
VIOLET = "#a78bfa"
PINK = "#f472b6"
GREEN = "#34d399"
DIM = "#64748b"
TEXT = "#e2e8f0"
MONO = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Liberation Mono',monospace"
SANS = "'Segoe UI','Inter',-apple-system,Helvetica,Arial,sans-serif"

QUERY = """
query($login:String!){
  user(login:$login){
    followers{totalCount}
    repositories(first:100, ownerAffiliations:OWNER, isFork:false,
                 orderBy:{field:PUSHED_AT, direction:DESC}){
      totalCount
      nodes{
        name description pushedAt stargazerCount
        primaryLanguage{name color}
        languages(first:10, orderBy:{field:SIZE, direction:DESC}){
          edges{size node{name color}}
        }
      }
    }
    contributionsCollection{
      contributionCalendar{
        totalContributions
        weeks{contributionDays{contributionCount date}}
      }
    }
  }
}"""


# ----------------------------------------------------------------- data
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
    """Offline data so the script can be previewed without a token."""
    rnd = random.Random(7)
    weeks = []
    for w in range(53):
        days = []
        for d in range(7):
            c = 0 if rnd.random() < 0.45 else int(rnd.expovariate(0.25))
            days.append({"contributionCount": c, "date": f"2026-W{w:02d}-{d}"})
        weeks.append({"contributionDays": days})
    langs = [("Python", "#3572A5", 900), ("Jupyter Notebook", "#DA5B0B", 700),
             ("TypeScript", "#3178c6", 300), ("JavaScript", "#f1e05a", 280),
             ("HTML", "#e34c26", 160), ("CSS", "#563d7c", 90), ("C", "#555555", 30)]
    repos = []
    for name, desc in [("portfolio-Ankit", "Animated portfolio"), ("VANI", "Personal AI assistant"),
                       ("SummaBrowse", "AI document summarizer"), ("Ask-Ace", "AI PDF study assistant"),
                       ("OmniCompare", "Compare anything with AI"), ("RAG-Chatbot-WattMonk", "RAG chatbot")]:
        repos.append({"name": name, "description": desc, "pushedAt": "2026-12-17T10:00:00Z",
                      "stargazerCount": 0, "primaryLanguage": {"name": "Python", "color": "#3572A5"},
                      "languages": {"edges": [{"size": s * 1000, "node": {"name": n, "color": c}}
                                              for n, c, s in langs]}})
    return {"followers": {"totalCount": 4},
            "repositories": {"totalCount": 26, "nodes": repos},
            "contributionsCollection": {"contributionCalendar": {
                "totalContributions": sum(d["contributionCount"] for w in weeks for d in w["contributionDays"]),
                "weeks": weeks}}}


# ------------------------------------------------------------- helpers
def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">'
            f'<defs>{defs}</defs>{body}</svg>\n')


def frame(w, h, title):
    return (f'<rect width="{w}" height="{h}" rx="18" fill="{BG}"/>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" '
            f'stroke="url(#edge)" stroke-width="1.5"/>'
            f'<circle cx="26" cy="24" r="5" fill="#ff5f57"/><circle cx="44" cy="24" r="5" fill="#febc2e"/>'
            f'<circle cx="62" cy="24" r="5" fill="#28c840"/>'
            f'<text x="{w/2}" y="28" fill="{DIM}" font-family="{MONO}" font-size="12" '
            f'text-anchor="middle">{escape(title)}</text>')


EDGE = (f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{CYAN}" stop-opacity=".7"/>'
        f'<stop offset=".5" stop-color="{VIOLET}" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="{PINK}" stop-opacity=".7"/></linearGradient>')


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1200, 440
    lines = [
        ("$", "./boot ankit.ai --mode=builder", CYAN),
        ("[ok]", "python · fastapi · rag · ai agents loaded", GREEN),
        ("[ok]", "30+ banking APIs integrated in production", GREEN),
        ("[ok]", "131 automated tests passing", GREEN),
        ("[ok]", "status: open to work · joining immediately", GREEN),
    ]
    body = [frame(W, H, "ankit@verma: ~/ai — zsh")]
    # faint grid
    body.append('<g stroke="#1e293b" stroke-width="1" opacity=".55">')
    for x in range(0, W, 40):
        body.append(f'<line x1="{x}" y1="44" x2="{x}" y2="{H-6}"/>')
    for y in range(44, H, 40):
        body.append(f'<line x1="6" y1="{y}" x2="{W-6}" y2="{y}"/>')
    body.append('</g>')

    # name + role
    body.append(
        f'<text x="48" y="118" font-family="{SANS}" font-weight="800" font-size="60" '
        f'fill="url(#name)" letter-spacing="2">ANKIT VERMA</text>'
        f'<text x="50" y="152" font-family="{MONO}" font-size="17" fill="{TEXT}">'
        f'AI Application Developer <tspan fill="{DIM}">·</tspan> Generative AI '
        f'<tspan fill="{DIM}">·</tspan> Python Backend</text>')

    # terminal lines typed one after another
    y0, step, t = 205, 34, 0.6
    for i, (tag, text, col) in enumerate(lines):
        y = y0 + i * step
        width = 110 + len(text) * 11.6
        body.append(f'<clipPath id="c{i}"><rect x="48" y="{y-22}" width="0" height="32">'
                    f'<animate attributeName="width" from="0" to="{width:.0f}" begin="{t:.2f}s" '
                    f'dur="{0.9 + len(text)*0.018:.2f}s" fill="freeze" calcMode="spline" '
                    f'keySplines=".4 0 .2 1" keyTimes="0;1"/></rect></clipPath>')
        body.append(f'<g clip-path="url(#c{i})" font-family="{MONO}" font-size="17">'
                    f'<text x="50" y="{y}" fill="{col}">{tag}</text>'
                    f'<text x="{50 + (len(tag)+1)*10.4:.0f}" y="{y}" fill="{TEXT}">{escape(text)}</text></g>')
        t += 0.9 + len(text) * 0.018 + 0.25
    cy = y0 + len(lines) * step
    body.append(f'<text x="50" y="{cy}" font-family="{MONO}" font-size="17" fill="{CYAN}" opacity="0">'
                f'$ <tspan fill="{TEXT}">_</tspan>'
                f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.01;.5;.51" '
                f'dur="1s" begin="{t:.2f}s" repeatCount="indefinite"/></text>')

    # neural network on the right, signals flowing through it
    layers = [4, 6, 6, 3]
    x_start, x_gap, top, bottom = 760, 120, 90, 410
    nodes = []
    for li, n in enumerate(layers):
        x = x_start + li * x_gap
        gap = (bottom - top) / (n + 1)
        nodes.append([(x, top + gap * (k + 1)) for k in range(n)])
    rnd = random.Random(3)
    body.append('<g>')
    pid = 0
    for li in range(len(layers) - 1):
        for a in nodes[li]:
            for b in nodes[li + 1]:
                body.append(f'<line x1="{a[0]}" y1="{a[1]:.1f}" x2="{b[0]}" y2="{b[1]:.1f}" '
                            f'stroke="#334155" stroke-width="1" opacity=".55"/>')
                if rnd.random() < 0.28:
                    dur = rnd.uniform(1.6, 3.2)
                    beg = rnd.uniform(0, 3) + li * 0.5
                    col = [CYAN, VIOLET, PINK][li % 3]
                    body.append(f'<circle r="2.6" fill="{col}" opacity="0">'
                                f'<animateMotion path="M{a[0]},{a[1]:.1f} L{b[0]},{b[1]:.1f}" '
                                f'dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>'
                                f'<animate attributeName="opacity" values="0;1;1;0" dur="{dur:.2f}s" '
                                f'begin="{beg:.2f}s" repeatCount="indefinite"/></circle>')
                    pid += 1
    labels_in = ["PDF", "API", "Query", "Data"]
    labels_out = ["Answer", "Agent", "Insight"]
    for li, layer in enumerate(nodes):
        for k, (x, y) in enumerate(layer):
            d = rnd.uniform(0, 2)
            body.append(f'<circle cx="{x}" cy="{y:.1f}" r="9" fill="{PANEL}" stroke="{CYAN if li in (0, 3) else VIOLET}" '
                        f'stroke-width="2"><animate attributeName="r" values="8;10;8" dur="2.4s" '
                        f'begin="{d:.2f}s" repeatCount="indefinite"/></circle>')
            if li == 0:
                body.append(f'<text x="{x-18}" y="{y+5:.1f}" font-family="{MONO}" font-size="12" '
                            f'fill="{DIM}" text-anchor="end">{labels_in[k]}</text>')
            if li == len(layers) - 1:
                body.append(f'<text x="{x+18}" y="{y+5:.1f}" font-family="{MONO}" font-size="12" '
                            f'fill="{TEXT}">{labels_out[k]}</text>')
    body.append('</g>')

    defs = EDGE + (f'<linearGradient id="name" x1="0" x2="1">'
                   f'<stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/>'
                   f'<stop offset="1" stop-color="{PINK}"/>'
                   f'<animate attributeName="x1" values="0;-1;0" dur="8s" repeatCount="indefinite"/>'
                   f'<animate attributeName="x2" values="1;2;1" dur="8s" repeatCount="indefinite"/>'
                   f'</linearGradient>')
    write("hero.svg", svg(W, H, "".join(body), defs))


# ------------------------------------------------------------ pipeline
def pipeline():
    W, H = 1200, 300
    steps = [("PDF / scan", "upload"), ("OCR + chunk", "Tesseract"), ("Embed", "vectors"),
             ("ChromaDB", "retrieve top-k"), ("LLM", "Groq"), ("Answer", "+ page citation")]
    body = [frame(W, H, "ask-and-ace :: how a question becomes a cited answer")]
    bw, bh, y = 150, 74, 110
    gap = (W - 80 - bw * len(steps)) / (len(steps) - 1)
    xs = [40 + i * (bw + gap) for i in range(len(steps))]
    track = f"M{xs[0]+bw/2:.0f},{y+bh/2} " + " ".join(f"L{x+bw/2:.0f},{y+bh/2}" for x in xs[1:])
    body.append(f'<path d="{track}" stroke="#1f2a44" stroke-width="3" fill="none"/>')
    body.append(f'<path d="{track}" stroke="url(#flow)" stroke-width="3" fill="none" '
                f'stroke-dasharray="14 18"><animate attributeName="stroke-dashoffset" from="64" to="0" '
                f'dur="1.2s" repeatCount="indefinite"/></path>')
    total = 6.0
    for i, (x, (name, sub)) in enumerate(zip(xs, steps)):
        col = [CYAN, CYAN, VIOLET, VIOLET, PINK, GREEN][i]
        lit = i / (len(steps) - 1)
        body.append(f'<g><rect x="{x:.0f}" y="{y}" width="{bw}" height="{bh}" rx="12" fill="{PANEL}" '
                    f'stroke="{col}" stroke-width="1.5"/>'
                    f'<rect x="{x:.0f}" y="{y}" width="{bw}" height="{bh}" rx="12" fill="{col}" opacity="0">'
                    f'<animate attributeName="opacity" values="0;0;.22;0;0" '
                    f'keyTimes="0;{max(lit-0.04,0):.3f};{lit:.3f};{min(lit+0.08,1):.3f};1" '
                    f'dur="{total}s" repeatCount="indefinite"/></rect>'
                    f'<text x="{x+bw/2:.0f}" y="{y+33}" font-family="{SANS}" font-weight="700" '
                    f'font-size="17" fill="{TEXT}" text-anchor="middle">{escape(name)}</text>'
                    f'<text x="{x+bw/2:.0f}" y="{y+55}" font-family="{MONO}" font-size="12" '
                    f'fill="{DIM}" text-anchor="middle">{escape(sub)}</text></g>')
    body.append(f'<circle r="7" fill="{TEXT}"><animateMotion path="{track}" dur="{total}s" '
                f'repeatCount="indefinite"/></circle>'
                f'<circle r="16" fill="{CYAN}" opacity=".18"><animateMotion path="{track}" dur="{total}s" '
                f'repeatCount="indefinite"/></circle>')
    body.append(f'<text x="40" y="250" font-family="{MONO}" font-size="14" fill="{DIM}">'
                f'<tspan fill="{GREEN}">✓</tspan> 143-page PDF indexed in ~6 s   '
                f'<tspan fill="{GREEN}">✓</tspan> answers only from your document   '
                f'<tspan fill="{GREEN}">✓</tspan> every claim linked to its page   '
                f'<tspan fill="{GREEN}">✓</tspan> 131 tests</text>')
    defs = EDGE + (f'<linearGradient id="flow" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/>'
                   f'<stop offset=".6" stop-color="{VIOLET}"/><stop offset="1" stop-color="{GREEN}"/>'
                   f'</linearGradient>')
    write("pipeline.svg", svg(W, H, "".join(body), defs))


# -------------------------------------------------------------- galaxy
def galaxy(user):
    """Last year's contributions laid out as a rotating spiral galaxy."""
    W, H = 600, 420
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    peak = max([d["contributionCount"] for d in days] + [1])
    active = sum(1 for d in days if d["contributionCount"] > 0)
    streak = best = 0
    for d in days:
        streak = streak + 1 if d["contributionCount"] > 0 else 0
        best = max(best, streak)
    cx, cy = 300, 232
    stars = []
    n = len(days)
    for i, d in enumerate(days):
        c = d["contributionCount"]
        arm = i % 2
        t = i / n
        ang = t * 4.2 * math.pi + arm * math.pi
        rad = 58 + t * 120
        x = cx + rad * math.cos(ang)
        y = cy + rad * math.sin(ang) * 0.62
        if c == 0:
            stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.1" fill="#334155"/>')
        else:
            k = c / peak
            col = CYAN if k < 0.34 else (VIOLET if k < 0.67 else PINK)
            r = 1.8 + 4.2 * math.sqrt(k)
            dur = 1.5 + (i % 7) * 0.4
            stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}">'
                         f'<animate attributeName="opacity" values="1;.35;1" dur="{dur:.1f}s" '
                         f'repeatCount="indefinite"/></circle>')
    body = [frame(W, H, "contribution galaxy · last 365 days"),
            f'<ellipse cx="{cx}" cy="{cy}" rx="175" ry="112" fill="url(#core)"/>',
            f'<ellipse cx="{cx}" cy="{cy}" rx="52" ry="34" fill="{BG}" opacity=".85"/>',
            f'<g><animateTransform attributeName="transform" type="rotate" '
            f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="240s" repeatCount="indefinite"/>'
            + "".join(stars) + '</g>',
            f'<text x="{cx}" y="{cy+8}" font-family="{SANS}" font-weight="800" font-size="28" '
            f'fill="{TEXT}" text-anchor="middle">{cal["totalContributions"]}</text>',
            f'<text x="{cx}" y="{cy+26}" font-family="{MONO}" font-size="11" fill="{DIM}" '
            f'text-anchor="middle">contributions</text>',
            f'<text x="24" y="{H-18}" font-family="{MONO}" font-size="12" fill="{DIM}">'
            f'active days <tspan fill="{CYAN}">{active}</tspan>   best streak '
            f'<tspan fill="{VIOLET}">{best}d</tspan>   peak day <tspan fill="{PINK}">{peak}</tspan></text>']
    defs = EDGE + (f'<radialGradient id="core"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".35"/>'
                   f'<stop offset=".5" stop-color="{CYAN}" stop-opacity=".07"/>'
                   f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>')
    write("galaxy.svg", svg(W, H, "".join(body), defs))


# ----------------------------------------------------------------- dna
def dna(user):
    """Language share across all own repos, drawn as a turning double helix."""
    W, H = 600, 420
    totals = {}
    for r in user["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            s, c = totals.get(n, (0, e["node"]["color"] or DIM))
            totals[n] = (s + e["size"], c)
    top = sorted(totals.items(), key=lambda kv: -kv[1][0])[:6]
    grand = sum(v[0] for _, v in top) or 1
    # rungs coloured by language, in proportion to bytes
    rungs = 34
    seq = []
    for name, (size, col) in top:
        seq += [col] * max(1, round(rungs * size / grand))
    seq = (seq + [DIM] * rungs)[:rungs]
    body = [frame(W, H, "code dna · language share across my repos")]
    x0, x1, cy, amp = 40, 330, 222, 58
    for i, col in enumerate(seq):
        x = x0 + (x1 - x0) * i / (rungs - 1)
        ph = i * 0.42
        vals = ";".join(f"{cy + amp*math.sin(ph + k*math.pi/6):.1f}" for k in range(13))
        vals2 = ";".join(f"{cy - amp*math.sin(ph + k*math.pi/6):.1f}" for k in range(13))
        y_a = cy + amp*math.sin(ph); y_b = cy - amp*math.sin(ph)
        body.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y_a:.1f}" y2="{y_b:.1f}" stroke="{col}" stroke-width="3" stroke-linecap="round">'
                    f'<animate attributeName="y1" values="{vals}" dur="4s" repeatCount="indefinite"/>'
                    f'<animate attributeName="y2" values="{vals2}" dur="4s" repeatCount="indefinite"/></line>')
        body.append(f'<circle cx="{x:.1f}" cy="{y_a:.1f}" r="4" fill="{CYAN}"><animate attributeName="cy" values="{vals}" '
                    f'dur="4s" repeatCount="indefinite"/></circle>'
                    f'<circle cx="{x:.1f}" cy="{y_b:.1f}" r="4" fill="{PINK}"><animate attributeName="cy" values="{vals2}" '
                    f'dur="4s" repeatCount="indefinite"/></circle>')
    ly = 96
    for name, (size, col) in top:
        pct = 100 * size / grand
        body.append(f'<rect x="370" y="{ly-11}" width="12" height="12" rx="3" fill="{col}"/>'
                    f'<text x="392" y="{ly}" font-family="{MONO}" font-size="13" fill="{TEXT}">{escape(name)}</text>'
                    f'<text x="572" y="{ly}" font-family="{MONO}" font-size="13" fill="{DIM}" '
                    f'text-anchor="end">{pct:.1f}%</text>'
                    f'<rect x="392" y="{ly+8}" width="180" height="4" rx="2" fill="#1e293b"/>'
                    f'<rect x="392" y="{ly+8}" width="0" height="4" rx="2" fill="{col}">'
                    f'<animate attributeName="width" from="0" to="{1.8*pct:.1f}" dur="1.6s" '
                    f'fill="freeze" begin=".3s"/></rect>')
        ly += 46
    body.append(f'<text x="24" y="{H-18}" font-family="{MONO}" font-size="12" fill="{DIM}">'
                f'{user["repositories"]["totalCount"]} original repos · measured by bytes of code</text>')
    write("dna.svg", svg(W, H, "".join(body), EDGE))


# ----------------------------------------------------------------- log
def ago(iso):
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    s = (datetime.now(timezone.utc) - dt).total_seconds()
    for unit, n in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= n:
            return f"{int(s // n)}{unit} ago"
    return "just now"


# Fallback one-liners for repos without a GitHub description.
TAGLINES = {
    "portfolio-Ankit": "animated portfolio · scroll-driven 3D",
    "VANI": "personal JARVIS-style voice assistant",
    "SummaBrowse": "OCR + NLP document summariser",
    "Ask-Ace": "RAG study assistant with page citations",
    "OmniCompare": "AI-powered side-by-side comparison",
    "ExamFodge-AI": "AI exam preparation helper",
    "RAG-Chatbot-WattMonk": "retrieval-augmented chatbot",
    "AI-Campaign-Generator-Indigo": "AI marketing campaign generator",
    "frontend-Indigo": "campaign generator front end",
    "Invoice-Extractor": "LLM invoice data extraction",
    "Agenda-Hub": "unified Zoom / Meet / Teams scheduler",
    "House-Price-Prediction": "regression model for house prices",
    "Hourly-Energy-Consumption-": "time-series energy forecasting",
    "Skin-cancer": "CNN skin-lesion classifier",
}
HIDE = {"newww"}


def log(user):
    """What I've pushed recently, as a live server log."""
    W = 1200
    repos = [r for r in user["repositories"]["nodes"]
             if r["name"] != USER and r["name"] not in HIDE][:6]
    H = 62 + 34 * len(repos)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    body = [frame(W, H, f"tail -f ~/shipping.log · refreshed {stamp}")]
    y = 72
    for i, r in enumerate(repos):
        lang = (r["primaryLanguage"] or {}).get("name", "—")
        col = (r["primaryLanguage"] or {}).get("color") or DIM
        desc = (r["description"] or "").strip() or TAGLINES.get(r["name"], "new commits")
        if len(desc) > 58:
            desc = desc[:57] + "…"
        beg = 0.3 + i * 0.35
        body.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{beg:.2f}s" '
                    f'dur=".4s" fill="freeze"/>'
                    f'<text y="{y}" font-family="{MONO}" font-size="15">'
                    f'<tspan x="28" fill="{DIM}">{ago(r["pushedAt"]):>8}</tspan>'
                    f'<tspan x="130" fill="{GREEN}">PUSH</tspan>'
                    f'<tspan x="190" fill="{CYAN}">{escape(r["name"])}</tspan>'
                    f'<tspan x="520" fill="{TEXT}">{escape(desc)}</tspan></text>'
                    f'<circle cx="1068" cy="{y-5}" r="5" fill="{col}"/>'
                    f'<text x="1082" y="{y}" font-family="{MONO}" font-size="12" fill="{DIM}">'
                    f'{escape(lang[:10])}</text></g>')
        y += 34
    write("log.svg", svg(W, H, "".join(body), EDGE))


# ----------------------------------------------------------- guestbook
def guestbook():
    """Visitors who signed via an issue, drawn as a constellation."""
    path = os.path.join(OUT, "..", "data", "guestbook.json")
    try:
        with open(path, encoding="utf-8") as f:
            book = json.load(f)
    except FileNotFoundError:
        book = []
    W, H = 1200, 230
    body = [frame(W, H, f"guestbook constellation · {len(book)} visitor{'s' if len(book) != 1 else ''} signed")]
    shown = book[-18:]
    rnd = random.Random(42)
    pts = []
    for i, g in enumerate(shown):
        x = 70 + (i * 1060 / max(len(shown) - 1, 1) if len(shown) > 1 else 530)
        y = 90 + rnd.uniform(0, 90)
        pts.append((x, y, g))
    for (x1, y1, _), (x2, y2, _) in zip(pts, pts[1:]):
        body.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#334155" '
                    f'stroke-dasharray="3 5"/>')
    for i, (x, y, g) in enumerate(pts):
        col = [CYAN, VIOLET, PINK, GREEN][i % 4]
        body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="{col}">'
                    f'<animate attributeName="r" values="4;7;4" dur="{2 + i % 3}s" repeatCount="indefinite"/></circle>'
                    f'<text x="{x:.0f}" y="{y+22:.0f}" font-family="{MONO}" font-size="12" fill="{TEXT}" '
                    f'text-anchor="middle">@{escape(g["login"][:16])}</text>')
    if not shown:
        body.append(f'<text x="{W/2}" y="125" font-family="{MONO}" font-size="16" fill="{DIM}" '
                    f'text-anchor="middle">no stars yet · be the first to sign ✦</text>')
    write("guestbook.svg", svg(W, H, "".join(body), EDGE))


def main():
    user = None
    if "--sample" not in sys.argv:
        user = fetch()
    if user is None:
        user = sample()
    hero()
    pipeline()
    galaxy(user)
    dna(user)
    log(user)
    guestbook()
    print("assets written to", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
