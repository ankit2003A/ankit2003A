#!/usr/bin/env python3
"""Adds the author of a `guestbook:` issue to data/guestbook.json."""
import json
import os
from datetime import datetime, timezone

event = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
issue = event["issue"]
login = issue["user"]["login"]
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "guestbook.json")
book = json.load(open(path, encoding="utf-8"))
if not any(g["login"] == login for g in book):
    book.append({"login": login, "at": datetime.now(timezone.utc).strftime("%Y-%m-%d")})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(book, f, indent=2)
print(f"signed: {login} ({len(book)} total)")
