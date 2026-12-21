#!/usr/bin/env python3
"""Draws the profile panels for github.com/ankit2003A in dark and light themes.

banner   – name, title, location, education (static)
pipeline – architecture of Ask & Ace (static)
stats    – real public GitHub activity from the GraphQL API (refreshed daily)

Standard library only. Run locally with --sample to preview without a token.
"""
import json
import os
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from html import escape

USER = os.environ.get("GH_USER", "ankit2003A")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

THEMES = {
    "dark": {"bg": "#0d1117", "panel": "#161b22", "line": "#30363d", "text": "#e6edf3",
             "muted": "#8b949e", "accent": "#2f81f7"},
    "light": {"bg": "#ffffff", "panel": "#f6f8fa", "line": "#d0d7de", "text": "#1f2328",
              "muted": "#59636e", "accent": "#0969da"},
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

QUERY = """
query($login:String!){
  user(login:$login){
    repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
      totalCount
      nodes{ name primaryLanguage{name color} }
    }
    contributionsCollection{
      contributionCalendar{ totalContributions weeks{contributionDays{contributionCount}} }
    }
  }
}"""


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
    return {"repositories": {"totalCount": 27, "nodes": [
                {"name": f"r{i}", "primaryLanguage": {"name": n, "color": c}} for i, (n, c) in enumerate(langs)]},
            "contributionsCollection": {"contributionCalendar": {
                "totalContributions": 94,
                "weeks": [{"contributionDays": [{"contributionCount": (i * 7 + d) % 5 == 0} for d in range(7)]}
                          for i in range(52)]}}}


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img">{body}</svg>\n')


def card(w, h, t):
    return (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{t["bg"]}" '
            f'stroke="{t["line"]}"/>')


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


# --------------------------------------------------------------- banner
def banner(t):
    W, H = 1000, 210
    b = [card(W, H, t),
         f'<rect x="40" y="44" width="4" height="122" rx="2" fill="{t["accent"]}"/>',
         f'<text x="66" y="92" font-family="{SANS}" font-size="44" font-weight="600" '
         f'fill="{t["text"]}">Ankit Verma</text>',
         f'<text x="68" y="128" font-family="{SANS}" font-size="20" fill="{t["text"]}">'
         f'AI Application Developer  ·  Generative AI  ·  Python Backend</text>',
         f'<text x="68" y="160" font-family="{SANS}" font-size="15" fill="{t["muted"]}">'
         f'Gurugram, India  ·  Remote / open to relocate  ·  B.Tech CSE (AI &amp; ML), GLA University, 2025</text>']
    return svg(W, H, "".join(b))


# ------------------------------------------------------------- pipeline
def pipeline(t):
    W, H = 1000, 190
    steps = [("Document", "uploaded PDF"), ("Parsing", "text + chunking"), ("Embedding", "vectorise"),
             ("Retrieval", "ChromaDB"), ("Generation", "LLM via Groq"), ("Answer", "with page citation")]
    b = [card(W, H, t),
         f'<text x="30" y="38" font-family="{SANS}" font-size="15" font-weight="600" fill="{t["text"]}">'
         f'Ask &amp; Ace: retrieval-augmented generation pipeline</text>']
    bw, bh, y = 136, 62, 62
    gap = (W - 60 - bw * len(steps)) / (len(steps) - 1)
    for i, (name, sub) in enumerate(steps):
        x = 30 + i * (bw + gap)
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="{t["panel"]}" '
                 f'stroke="{t["line"]}"/>'
                 f'<text x="{x+bw/2:.1f}" y="{y+27}" font-family="{SANS}" font-size="15" font-weight="600" '
                 f'fill="{t["text"]}" text-anchor="middle">{name}</text>'
                 f'<text x="{x+bw/2:.1f}" y="{y+47}" font-family="{SANS}" font-size="12" '
                 f'fill="{t["muted"]}" text-anchor="middle">{sub}</text>')
        if i < len(steps) - 1:
            ax = x + bw + 6
            bx = x + bw + gap - 6
            b.append(f'<line x1="{ax:.1f}" y1="{y+bh/2}" x2="{bx-6:.1f}" y2="{y+bh/2}" stroke="{t["accent"]}" '
                     f'stroke-width="1.5"/><path d="M{bx-7:.1f},{y+bh/2-4} L{bx:.1f},{y+bh/2} '
                     f'L{bx-7:.1f},{y+bh/2+4} Z" fill="{t["accent"]}"/>')
    b.append(f'<text x="30" y="166" font-family="{SANS}" font-size="13" fill="{t["muted"]}">'
             f'143-page PDF indexed in about 6 seconds  ·  answers restricted to the source document  ·  '
             f'131 automated tests  ·  FastAPI, React, Docker</text>')
    return svg(W, H, "".join(b))


# ---------------------------------------------------------------- stats
def stats(user, t):
    W, H = 1000, 200
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    active = sum(1 for c in days if c)
    repos = user["repositories"]["nodes"]
    langs = Counter()
    colors = {}
    for r in repos:
        pl = r["primaryLanguage"]
        if pl:
            langs[pl["name"]] += 1
            colors[pl["name"]] = pl["color"] or t["muted"]
    total_l = sum(langs.values()) or 1
    top = langs.most_common(5)
    other = total_l - sum(c for _, c in top)

    metrics = [(str(cal["totalContributions"]), "public contributions, last 12 months"),
               (str(active), "active days, last 12 months"),
               (str(user["repositories"]["totalCount"]), "original public repositories")]
    b = [card(W, H, t),
         f'<text x="30" y="38" font-family="{SANS}" font-size="15" font-weight="600" fill="{t["text"]}">'
         f'Public activity</text>']
    for i, (val, label) in enumerate(metrics):
        x = 30 + i * 230
        b.append(f'<text x="{x}" y="88" font-family="{SANS}" font-size="32" font-weight="600" '
                 f'fill="{t["text"]}">{val}</text>'
                 f'<text x="{x}" y="112" font-family="{SANS}" font-size="13" fill="{t["muted"]}">{label}</text>')
    # primary-language bar
    bx, by, bw = 30, 140, W - 60
    b.append(f'<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="8" rx="4"/></clipPath>'
             f'<g clip-path="url(#bar)">')
    x = bx
    segs = top + ([("Other", other)] if other else [])
    for name, c in segs:
        w = bw * c / total_l
        b.append(f'<rect x="{x:.1f}" y="{by}" width="{w:.1f}" height="8" fill="{colors.get(name, t["line"])}"/>')
        x += w
    b.append('</g>')
    lx = bx
    for name, c in segs:
        label = f"{name} {100*c/total_l:.0f}%"
        b.append(f'<circle cx="{lx+5}" cy="{by+30}" r="5" fill="{colors.get(name, t["line"])}"/>'
                 f'<text x="{lx+16}" y="{by+35}" font-family="{SANS}" font-size="13" fill="{t["text"]}">'
                 f'{escape(label)}</text>')
        lx += 26 + len(label) * 7.4
    stamp = datetime.now(timezone.utc).strftime("%d %b %Y")
    b.append(f'<text x="{W-30}" y="38" font-family="{SANS}" font-size="12" fill="{t["muted"]}" '
             f'text-anchor="end">Primary language by repository · updated {stamp}</text>')
    return svg(W, H, "".join(b))


def main():
    user = None if "--sample" in sys.argv else fetch()
    if user is None:
        user = sample()
    for name, t in THEMES.items():
        write(f"banner-{name}.svg", banner(t))
        write(f"pipeline-{name}.svg", pipeline(t))
        write(f"stats-{name}.svg", stats(user, t))
    print("assets written to", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
