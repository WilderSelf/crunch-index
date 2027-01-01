#!/usr/bin/env python3
"""Copy the site from the project folder into docs/, checking the data first.

Usage: python3 publish.py [source folder holding index.html and games.json]
"""
import json
import re
import sys
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/crunch-site/site")
OUT = Path(__file__).parent / "docs"
DIMS = {"build", "resolve", "tactics", "tracking", "systems", "reference"}
LISTS = ("family", "resolution", "genre")


def check(games):
    bad = []
    for key in ("name", "rank"):
        if len({g[key] for g in games}) != len(games):
            bad.append(f"duplicate {key}")
    for g in games:
        name = g["name"]
        if set(g["scores"]) != DIMS or set(g["why"]) != DIMS:
            bad.append(f"{name}: wrong set of areas")
        if not all(v in range(1, 11) for v in [g["overall"], *g["scores"].values()]):
            bad.append(f"{name}: crunch score outside 1-10")
        if not all(g[k] in range(1, 6) for k in ("learning", "friction")):
            bad.append(f"{name}: learning or friction outside 1-5")
        if not all(g["why"].values()) or not g["roll"] or not all(g[k] for k in LISTS):
            bad.append(f"{name}: empty explanation or tag")
        if g["confidence"] not in ("Strong", "Moderate", "Limited", "Unrated"):
            bad.append(f"{name}: unknown confidence {g['confidence']!r}")
    return bad


def public_page(html, count):
    """Swap the Claude-only preview hooks for what a public page needs."""
    about = (f"Compare {count} tabletop RPGs by mechanical crunch. Each game is scored 1 to 10 "
             "across character building, resolution, tactics, tracking, subsystems and reference.")
    head = f"""<meta name="description" content="{about}">
<link rel="canonical" href="https://wilderself.github.io/crunch-index/">
<meta property="og:type" content="website">
<meta property="og:title" content="Crunch Index: how crunchy is each RPG?">
<meta property="og:description" content="{about}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">"""
    html, n = re.subn(r'<meta name="claude:search"[^>]*>', lambda _: head, html)
    html, m = re.subn(r"const hot=window\.claude\?\.hot;.*\n.*start\(hot\?\.data\);", "start();", html)
    html, t = re.subn(r"<title>.*?</title>", "<title>Crunch Index: how crunchy is each RPG?</title>", html)
    dispute = ('<h3>Disagree with a score?</h3><p><a href="https://github.com/WilderSelf/crunch-index/issues/new">'
               'Open an issue on GitHub</a> naming the game, the area and the rule that changes your mind.</p>')
    html, f = re.subn(r"</div>\n</div></footer>", lambda _: dispute + "</div>\n</div></footer>", html)
    # Visit counter, added here so that the private preview is never counted.
    counter = ('<script data-goatcounter="https://wilderself.goatcounter.com/count" '
               'async src="//gc.zgo.at/count.js"></script>\n')
    html, c = re.subn(r"(?=</body>)", lambda _: counter, html)
    if (n, m, t, f, c) != (1, 1, 1, 1, 1):
        sys.exit("index.html changed shape: update public_page() to match")
    return html


games = json.loads((SRC / "games.json").read_text("utf-8"))
if problems := check(games):
    sys.exit("Not published:\n" + "\n".join(problems))
(OUT / "index.html").write_text(public_page((SRC / "index.html").read_text("utf-8"), len(games)), "utf-8")
# One game per line keeps the public change history readable.
lines = ",\n".join(json.dumps(g, ensure_ascii=False) for g in games)
(OUT / "games.json").write_text(f"[\n{lines}\n]\n", "utf-8")
print(f"{len(games)} games ready in {OUT}")
