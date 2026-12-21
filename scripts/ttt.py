#!/usr/bin/env python3
"""Issue-driven tic-tac-toe against a minimax AI.

Visitors open an issue titled `ttt: move N` (N = 1..9) or `ttt: new`.
This script applies the move, lets the AI reply, updates data/ttt.json,
redraws assets/ttt-{dark,light}.svg and rewrites the board section of
README.md. It prints a one-line result that the workflow posts as a comment.

Usage: ttt.py "<issue title>" <github login>     (or: ttt.py --render)
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from html import escape

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
STATE = os.path.join(ROOT, "data", "ttt.json")
REPO = "ankit2003A/ankit2003A"
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
THEMES = {
    "dark": {"bg": "#0d1117", "panel": "#161b22", "line": "#30363d", "text": "#e6edf3",
             "muted": "#8b949e", "x": "#2f81f7", "o": "#a371f7", "win": "#2da44e"},
    "light": {"bg": "#ffffff", "panel": "#f6f8fa", "line": "#d0d7de", "text": "#1f2328",
              "muted": "#59636e", "x": "#0969da", "o": "#8250df", "win": "#1a7f37"},
}


# ------------------------------------------------------------------ game
def winner(b):
    for a, c, d in LINES:
        if b[a] != " " and b[a] == b[c] == b[d]:
            return b[a], (a, c, d)
    return (None, None) if " " in b else ("draw", None)


def minimax(b, player, alpha=-2, beta=2):
    """Returns (score, move) from O's point of view: +1 O wins, -1 X wins."""
    w, _ = winner(b)
    if w == "O":
        return 1, None
    if w == "X":
        return -1, None
    if w == "draw":
        return 0, None
    best_move = None
    # prefer centre, then corners, then edges: same result, more natural play
    order = [i for i in (4, 0, 2, 6, 8, 1, 3, 5, 7) if b[i] == " "]
    if player == "O":
        best = -2
        for m in order:
            b[m] = "O"
            s, _ = minimax(b, "X", alpha, beta)
            b[m] = " "
            if s > best:
                best, best_move = s, m
            alpha = max(alpha, s)
            if alpha >= beta:
                break
    else:
        best = 2
        for m in order:
            b[m] = "X"
            s, _ = minimax(b, "O", alpha, beta)
            b[m] = " "
            if s < best:
                best, best_move = s, m
            beta = min(beta, s)
            if alpha >= beta:
                break
    return best, best_move


def load():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"board": " " * 9, "players": [], "last": "", "stats": {"games": 0, "human": 0, "ai": 0, "draw": 0},
                "recent": []}


def save(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2)


def finish(st, result, login):
    st["stats"]["games"] += 1
    st["stats"][result] += 1
    st["recent"] = ([{"login": login, "result": result,
                      "date": datetime.now(timezone.utc).strftime("%Y-%m-%d")}] + st["recent"])[:5]


def play(st, title, login):
    st["rev"] = st.get("rev", 0) + 1
    b = list(st["board"])
    if re.search(r"ttt:\s*new", title, re.I):
        st.update(board=" " * 9, players=[], last=f"@{login} started a new game")
        return "New game started. You're ❌, make the first move on the profile."
    m = re.search(r"ttt:\s*move\s*([1-9])", title, re.I)
    if not m:
        return "I couldn't read that move. Use the links on the profile."
    i = int(m.group(1)) - 1
    if winner(b)[0]:
        return "This game is already over. Start a new one from the profile."
    if b[i] != " ":
        return f"Square {i+1} is already taken. Pick an empty square."
    b[i] = "X"
    if login not in st["players"]:
        st["players"].append(login)
    w, _ = winner(b)
    if w is None:
        _, ai = minimax(b, "O")
        b[ai] = "O"
        w, _ = winner(b)
        st["last"] = f"@{login} played {i+1} · AI replied {ai+1}"
        msg = f"You played square {i+1}; the AI replied with square {ai+1}."
    else:
        st["last"] = f"@{login} played {i+1}"
        msg = f"You played square {i+1}."
    st["board"] = "".join(b)
    if w == "X":
        finish(st, "human", login)
        msg += " 🏆 You beat the AI! That shouldn't be possible. Please tell Ankit how you did it."
    elif w == "O":
        finish(st, "ai", login)
        msg += " The AI wins this one. Start a new game from the profile."
    elif w == "draw":
        finish(st, "draw", login)
        msg += " It's a draw, the best result possible against minimax."
    return msg


# ---------------------------------------------------------------- render
def text(x, y, s, t, size=14, weight=400, color=None, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color or t["text"]}" text-anchor="{anchor}">{s}</text>')


def board_svg(st, t):
    W, H = 1000, 380
    b = list(st["board"])
    w, line = winner(b)
    s = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{t["bg"]}" stroke="{t["line"]}"/>']
    cell, gx, gy = 96, 40, 52
    for i in range(9):
        r, c = divmod(i, 3)
        x, y = gx + c * (cell + 8), gy + r * (cell + 8)
        hl = line and i in line
        s.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="10" fill="{t["panel"]}" '
                 f'stroke="{t["win"] if hl else t["line"]}" stroke-width="{2 if hl else 1}"/>')
        cx, cy = x + cell / 2, y + cell / 2
        if b[i] == "X":
            s.append(f'<g stroke="{t["x"]}" stroke-width="7" stroke-linecap="round">'
                     f'<line x1="{cx-22}" y1="{cy-22}" x2="{cx+22}" y2="{cy+22}"/>'
                     f'<line x1="{cx+22}" y1="{cy-22}" x2="{cx-22}" y2="{cy+22}"/></g>')
        elif b[i] == "O":
            s.append(f'<circle cx="{cx}" cy="{cy}" r="25" fill="none" stroke="{t["o"]}" stroke-width="7"/>')
        else:
            s.append(text(cx, cy + 6, str(i + 1), t, 18, 500, t["line"], "middle"))
    if line:
        a, z = line[0], line[2]
        (ra, ca), (rz, cz) = divmod(a, 3), divmod(z, 3)
        x1, y1 = gx + ca * (cell + 8) + cell / 2, gy + ra * (cell + 8) + cell / 2
        x2, y2 = gx + cz * (cell + 8) + cell / 2, gy + rz * (cell + 8) + cell / 2
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{t["win"]}" stroke-width="6" '
                 f'stroke-linecap="round"><animate attributeName="x2" from="{x1}" to="{x2}" dur=".6s" fill="freeze"/>'
                 f'<animate attributeName="y2" from="{y1}" to="{y2}" dur=".6s" fill="freeze"/></line>')

    # right side: title, status, scoreboard
    rx = 400
    status = {"X": "You won 🏆", "O": "AI wins", "draw": "Draw"}.get(w, "Your move · you play X")
    s += [text(rx, 70, "Can you beat my AI?", t, 26, 700),
          text(rx, 98, "Tic-tac-toe against a minimax agent with alpha-beta pruning.", t, 14, 400, t["muted"]),
          text(rx, 140, escape(status), t, 18, 600, {"X": t["win"], "O": t["o"], "draw": t["x"]}.get(w, t["x"])),
          text(rx, 164, escape(st.get("last") or "No moves yet. Pick a square below."), t, 13, 400, t["muted"])]
    stt = st["stats"]
    boxes = [("games played", stt["games"], t["text"]), ("human wins", stt["human"], t["win"]),
             ("draws", stt["draw"], t["x"]), ("AI wins", stt["ai"], t["o"])]
    for k, (label, val, col) in enumerate(boxes):
        x = rx + k * 142
        s.append(f'<rect x="{x}" y="190" width="130" height="70" rx="10" fill="{t["panel"]}" stroke="{t["line"]}"/>')
        s.append(text(x + 16, 228, val, t, 26, 700, col))
        s.append(text(x + 16, 248, label, t, 12, 400, t["muted"]))
    s.append(text(rx, 292, "Recent games", t, 13, 600))
    if st["recent"]:
        for k, r in enumerate(st["recent"][:3]):
            res = {"human": "beat the AI", "ai": "lost to the AI", "draw": "drew with the AI"}[r["result"]]
            s.append(text(rx, 316 + k * 20, f'@{escape(r["login"])} {res} · {r["date"]}', t, 13, 400, t["muted"]))
    else:
        s.append(text(rx, 316, "No finished games yet. Be the first.", t, 13, 400, t["muted"]))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img">{"".join(s)}</svg>\n')


def issue_link(title, label):
    from urllib.parse import quote
    body = quote("Just press **Create**. The AI replies and updates the board on the profile within about a minute.")
    return f"[{label}](https://github.com/{REPO}/issues/new?title={quote(title)}&body={body})"


def readme_section(st):
    b = list(st["board"])
    over = winner(b)[0] is not None
    rows = []
    for r in range(3):
        cells = []
        for c in range(3):
            i = r * 3 + c
            if b[i] == "X":
                cells.append("❌")
            elif b[i] == "O":
                cells.append("⭕")
            elif over:
                cells.append(" ")
            else:
                cells.append(issue_link(f"ttt: move {i+1}", f"**{i+1}**"))
        rows.append("| " + " | ".join(cells) + " |")
    table = "| | | |\n|:-:|:-:|:-:|\n" + "\n".join(rows)
    new_game = issue_link("ttt: new", "🔄 Start a new game")
    rev = st.get("rev", 0)
    result = {"X": "🏆 You beat the AI!", "O": "The AI won this game.", "draw": "Game over: it's a draw."}
    w = winner(b)[0]
    prompt = (f"**{result[w]} Start a new game to play again.**" if w
              else "**Click a square to make your move:**")
    return f"""<!--TTT:START-->
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/ttt/board-{rev}-dark.svg"><img src="assets/ttt/board-{rev}-light.svg" width="100%" alt="Tic-tac-toe against a minimax AI"></picture>

<div align="center">

{prompt}

{table}

{new_game} · <sub>Each move opens a GitHub issue. A GitHub Action plays the AI's reply, updates this board and closes the issue.</sub>

</div>
<!--TTT:END-->"""


def render(st):
    # A new filename for every move, so GitHub's image cache can never show a stale board.
    folder = os.path.join(ROOT, "assets", "ttt")
    os.makedirs(folder, exist_ok=True)
    for old in os.listdir(folder):
        os.remove(os.path.join(folder, old))
    for name, t in THEMES.items():
        with open(os.path.join(folder, f"board-{st.get('rev', 0)}-{name}.svg"), "w", encoding="utf-8") as f:
            f.write(board_svg(st, t))
    path = os.path.join(ROOT, "README.md")
    readme = open(path, encoding="utf-8").read()
    readme = re.sub(r"<!--TTT:START-->.*?<!--TTT:END-->", lambda _: readme_section(st), readme, flags=re.S)
    open(path, "w", encoding="utf-8").write(readme)


def main():
    st = load()
    if sys.argv[1:2] == ["--render"]:
        render(st)
        save(st)
        return
    msg = play(st, sys.argv[1], sys.argv[2])
    save(st)
    render(st)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"message={msg}\n")
    print(msg)


if __name__ == "__main__":
    main()
