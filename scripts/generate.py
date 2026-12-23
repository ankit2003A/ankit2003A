#!/usr/bin/env python3
"""Draws the profile panels for github.com/ankit2003A in dark and light themes.

banner      – name, title, location and key facts (static)
experience  – work history timeline (static, from resume)
project-*   – one card per featured project (static)
skills      – grouped skill chips (static)
pipeline    – Ask & Ace architecture (static)
social-*    – animated link buttons (static)
orbit       – tech stack orbiting the core (static)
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
    b.append(f'<linearGradient id="sw"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity=".35"/></linearGradient>'
             f'<rect x="{hx:.1f}" y="{hy-3}" width="70" height="{7*(cell+gap)+3:.1f}" fill="url(#sw)" opacity="0">'
             f'<animate attributeName="x" values="{hx:.1f};{W-hx-70:.1f}" dur="6s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.9;1" dur="6s" '
             f'repeatCount="indefinite"/></rect>')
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
            f'<stop offset="0" stop-color="#7C3AED"/><stop offset=".33" stop-color="#0891B2"/><stop offset=".66" '
            f'stop-color="#059669"/><stop offset="1" stop-color="#7C3AED"/><animateTransform '
            f'attributeName="gradientTransform" type="translate" values="0 0;{W} 0" dur="6s" repeatCount="indefinite"/>'
            f'</linearGradient><linearGradient id="s"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" '
            f'stop-color="{t["accent"]}" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
            f'</linearGradient><clipPath id="c"><rect x="2" y="2" width="{W-4}" height="{H-4}" rx="16"/></clipPath>')
    b = (f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="16" fill="{t["panel"]}" stroke="url(#g)" stroke-width="2"/>'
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
             f'stroke="url(#grad)" stroke-width="3"/>' + text(cx, cy + 8, "AV", t, 23, 700, anchor="middle"))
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
    px = [x0 + (x1 - x0) * i / (len(vals) - 1) for i in range(len(vals))]
    py = [y0 - (y0 - y1) * v / ymax for v in vals]
    # monotone curve: horizontal tangents, so it never dips below zero or overshoots a peak
    line = f"M{px[0]:.1f},{py[0]:.1f}"
    for i in range(1, len(vals)):
        m = (px[i - 1] + px[i]) / 2
        line += f" C{m:.1f},{py[i-1]:.1f} {m:.1f},{py[i]:.1f} {px[i]:.1f},{py[i]:.1f}"
    b = [card(W, H, t), text(30, 36, "Contributions per week", t, 16, 600)]
    for v in range(0, ymax + 1, step):
        y = y0 - (y0 - y1) * v / ymax
        b.append(f'<line x1="{x0}" x2="{x1}" y1="{y:.1f}" y2="{y:.1f}" stroke="{t["line"]}" '
                 f'stroke-opacity="{1 if v == 0 else .5}"/>' + text(x0 - 10, f"{y+4:.1f}", v, t, 11.5, 400, t["muted"], "end"))
    seen, last_x = None, -99
    for d, x in zip(first, px):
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
        anchor = "end" if px[pk] > x1 - 90 else "start" if px[pk] < x0 + 90 else "middle"
        b.append(f'<circle cx="{px[pk]:.1f}" cy="{py[pk]:.1f}" r="4" fill="{t["accent2"]}" stroke="{t["bg"]}" stroke-width="2"/>'
                 + text(f"{px[pk]:.1f}", f"{py[pk]-11:.1f}", f"Peak: {vals[pk]}, week of {first[pk].day} {first[pk]:%b}",
                        t, 12, 600, anchor=anchor))
    # languages donut
    langs = Counter(r["primaryLanguage"]["name"] for r in user["repositories"]["nodes"] if r["primaryLanguage"])
    total = sum(langs.values()) or 1
    main5 = [(n, c) for n, c in langs.most_common() if n in LANG[mode]]
    rest = total - sum(c for _, c in main5)
    segs = [(n, c, LANG[mode][n]) for n, c in main5] + ([("Other", rest, t["muted"])] if rest > 0 else [])
    b.append(f'<line x1="640" x2="640" y1="24" y2="{H-24}" stroke="{t["line"]}"/>'
             + text(664, 36, "Main language by repository", t, 16, 600))
    cx, cy, r = 742, 186, 58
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
        write(f"banner-{name}.svg", banner(t))
        write(f"experience-{name}.svg", experience(t))
        write(f"skills-{name}.svg", skills(t))
        write(f"pipeline-{name}.svg", pipeline(t))
        write(f"stats-{name}.svg", stats(user, t))
        write(f"graphs-{name}.svg", graphs(user, t, name))
        write(f"orbit-{name}.svg", orbit(t))
        for i, item in enumerate(SOCIAL):
            write(f"social-{item[0]}-{name}.svg", social(item, t, i))
        for p in PROJECTS:
            write(f"project-{p[0]}-{name}.svg", project(p, t))
    print("assets written to", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
