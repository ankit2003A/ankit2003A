#!/usr/bin/env python3
"""Draws the profile panels for github.com/ankit2003A in dark and light themes.

banner      – name, title, location and key facts (static)
experience  – work history timeline (static, from resume)
project-*   – one card per featured project (static)
skills      – grouped skill chips (static)
pipeline    – Ask & Ace architecture (static)
stats       – real public GitHub activity from the GraphQL API (refreshed daily)

Standard library only. Run with --sample to preview without a token.
"""
import base64
import json
import os
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from html import escape

USER = os.environ.get("GH_USER", "ankit2003A")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

THEMES = {  # same palette as the dark.svg / light.svg hero
    "dark": {"bg": "#0B1220", "panel": "#0F172A", "line": "#2A3750", "text": "#F8FAFC",
             "muted": "#94A3B8", "accent": "#22D3EE", "accent2": "#A78BFA", "chip": "#1E293B",
             "chiptext": "#A5F3FC", "heat": ["#1A2436", "#0E4A5C", "#0E7490", "#06B6D4", "#67E8F9"]},
    "light": {"bg": "#FFFFFF", "panel": "#F8FAFC", "line": "#CBD5E1", "text": "#0F172A",
              "muted": "#475569", "accent": "#0E7490", "accent2": "#7C3AED", "chip": "#EFF6FF",
              "chiptext": "#1D4ED8", "heat": ["#E8EEF5", "#A5F3FC", "#22D3EE", "#0891B2", "#155E75"]},
}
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
      contributionCalendar{ totalContributions weeks{contributionDays{contributionCount}} }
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
                "weeks": [{"contributionDays": [{"contributionCount": ((i * 7 + d) * 37) % 11 // 3}
                                                for d in range(7)]} for i in range(53)]}}}


# --------------------------------------------------------------- helpers
def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img"><defs>{defs}</defs>{body}</svg>\n')


def card(w, h, t, rx=12):
    return (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{rx}" fill="{t["bg"]}" '
            f'stroke="{t["line"]}"/>')


def topbar(w):
    return (f'<clipPath id="tb"><rect x="0.5" y="0.5" width="{w-1}" height="40" rx="12"/></clipPath>'
            f'<rect x="0" y="0" width="{w}" height="4" fill="url(#grad)" clip-path="url(#tb)"/>')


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
        out.append(f'<rect x="{cx:.1f}" y="{cy}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{t["chip"]}"/>'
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
def banner(t):
    W, H = 1000, 240
    b = [card(W, H, t), topbar(W)]
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.2" fill="{t["line"]}"/>'
                   for x in range(640, 980, 18) for y in range(24, 230, 18))
    b.append(f'<g opacity=".7">{dots}</g>')
    b += [fade(text(48, 96, "Ankit Verma", t, 46, 700), 0.1),
          fade(text(50, 132, "AI Application Developer", t, 21, 500, t["accent"]), 0.3),
          fade(text(50, 162, "Generative AI  ·  Python Backend  ·  FastAPI", t, 16, 400), 0.45),
          fade(text(50, 200, "Gurugram, India  ·  Remote / open to relocate", t, 14, 400, t["muted"]), 0.6)]
    facts = [("1.5+ yrs", "industry &amp; freelance experience"), ("30+", "banking APIs integrated"),
             ("2025", "B.Tech CSE (AI &amp; ML), GLA University")]
    y = 72
    for i, (big, small) in enumerate(facts):
        g = (f'<rect x="640" y="{y-34}" width="330" height="52" rx="10" fill="{t["panel"]}" '
             f'stroke="{t["line"]}"/>' + text(660, y - 2, big, t, 20, 700, t["accent"]) +
             text(660 + len(big) * 12 + 12, y - 3, small, t, 13, 400, t["muted"]))
        b.append(fade(g, 0.5 + i * 0.18))
        y += 62
    return svg(W, H, "".join(b), grad(t))


def experience(t):
    W = 1000
    row = 92
    H = 56 + row * len(EXPERIENCE)
    b = [card(W, H, t), text(30, 36, "Experience", t, 16, 600)]
    x_line = 210
    b.append(f'<line x1="{x_line}" y1="62" x2="{x_line}" y2="{H-30}" stroke="{t["line"]}" stroke-width="2"/>')
    y = 78
    for i, (period, role, org, desc) in enumerate(EXPERIENCE):
        col = t["accent"] if i == 0 else t["muted"]
        if i == 0:
            b.append(f'<circle cx="{x_line}" cy="{y}" r="7" fill="none" stroke="{t["accent"]}" stroke-width="2">'
                     f'<animate attributeName="r" values="7;15" dur="2s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values=".7;0" dur="2s" repeatCount="indefinite"/></circle>')
        g = (text(30, y + 4, period, t, 13, 500, t["muted"]) +
             f'<circle cx="{x_line}" cy="{y}" r="7" fill="{t["bg"]}" stroke="{col}" stroke-width="2.5"/>' +
             (f'<circle cx="{x_line}" cy="{y}" r="3" fill="{t["accent"]}"/>' if i == 0 else "") +
             text(236, y + 5, escape(role), t, 16, 600) +
             text(236, y + 27, escape(org), t, 13, 400, t["accent"]) +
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
    body = [text(24, ty, name, t, 19, 700), text(24, ty + 22, kind, t, 13, 500, t["accent"])]
    for i, ln in enumerate(lines):
        body.append(text(24, ty + 50 + i * 20, escape(ln), t, 13.5, 400, t["muted"]))
    chip_svg, _ = chips(24, ty + 108, stack, t, W - 24, 11.5, 6, 22)
    body.append(chip_svg)
    b.append(fade("".join(body), 0.2))
    return svg(W, H, "".join(b))


def skills(t):
    W = 1000
    body = [text(30, 36, "Technical skills", t, 16, 600)]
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
    b = [card(W, H, t), text(30, 38, "Ask &amp; Ace · retrieval-augmented generation pipeline", t, 15, 600)]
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


def stats(user, t):
    W, H = 1000, 300
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-53:]
    days = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
    active = sum(1 for c in days if c)
    peak = max(days + [1])
    langs, colors = Counter(), {}
    for r in user["repositories"]["nodes"]:
        pl = r["primaryLanguage"]
        if pl:
            langs[pl["name"]] += 1
            colors[pl["name"]] = pl["color"] or t["muted"]
    total_l = sum(langs.values()) or 1
    top = langs.most_common(5)
    other = total_l - sum(c for _, c in top)
    segs = top + ([("Other", other)] if other else [])

    b = [card(W, H, t), text(30, 36, "Public activity", t, 16, 600),
         text(W - 30, 36, f"Updated {datetime.now(timezone.utc).strftime('%d %b %Y')}", t, 12, 400,
              t["muted"], "end")]
    metrics = [(cal["totalContributions"], "contributions, last 12 months"), (active, "active days"),
               (user["repositories"]["totalCount"], "public repositories")]
    mx = 30
    for val, label in metrics:
        b.append(text(mx, 84, val, t, 28, 700))
        b.append(text(mx, 106, label, t, 12, 400, t["muted"]))
        mx += max(130, len(label) * 7 + 30)
    # language split, top right
    bx, by, bw = 540, 60, 430
    b.append(text(bx, by - 6, "Primary language by repository", t, 11.5, 600, t["muted"]))
    b.append(f'<clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="8" rx="4"/></clipPath>'
             f'<g clip-path="url(#bar)">')
    x = bx
    for name, c in segs:
        w = bw * c / total_l
        b.append(f'<rect x="{x:.1f}" y="{by}" width="0" height="8" fill="{colors.get(name, t["line"])}">'
                 f'<animate attributeName="width" from="0" to="{w:.1f}" begin="{0.3 + (x-bx)/bw*0.9:.2f}s" '
                 f'dur=".5s" fill="freeze"/></rect>')
        x += w
    b.append('</g>')
    for i, (name, c) in enumerate(segs):
        cx = bx + (i % 3) * 145
        cy = by + 32 + (i // 3) * 22
        label = f"{name} {100*c/total_l:.0f}%"
        b.append(f'<circle cx="{cx+5}" cy="{cy-4}" r="4.5" fill="{colors.get(name, t["line"])}"/>')
        b.append(text(cx + 15, cy, escape(label), t, 12, 400))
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
    ly = hy + 7 * (cell + gap) + 18
    b.append(text(f"{hx:.1f}", ly, "Contributions, last 12 months", t, 11.5, 400, t["muted"]))
    right = hx + n * (cell + gap) - gap
    lx = right - 30 - 5 * (cell + 3)
    b.append(text(f"{lx-6:.1f}", ly, "Less", t, 11.5, 400, t["muted"], "end"))
    for i in range(5):
        b.append(f'<rect x="{lx + i*(cell+3):.1f}" y="{ly-11}" width="{cell}" height="{cell}" rx="3" '
                 f'fill="{t["heat"][i]}"/>')
    b.append(text(f"{right:.1f}", ly, "More", t, 11.5, 400, t["muted"], "end"))
    return svg(W, H, "".join(b))


def main():
    user = None if "--sample" in sys.argv else fetch()
    if user is None:
        user = sample()
    for name, t in THEMES.items():
        write(f"banner-{name}.svg", banner(t))
        write(f"experience-{name}.svg", experience(t))
        write(f"skills-{name}.svg", skills(t))
        write(f"pipeline-{name}.svg", pipeline(t))
        write(f"stats-{name}.svg", stats(user, t))
        for p in PROJECTS:
            write(f"project-{p[0]}-{name}.svg", project(p, t))
    print("assets written to", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
