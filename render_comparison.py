"""Regenerate the static card region; site visitors need no JS or build."""
import json
import sys
import re
from itertools import groupby
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parent
out = root / "competition.html"
rows = json.loads((root / "comparison.json").read_text())
cards = []
section_names = []
assert len(rows) == len({row["name"].casefold() for row in rows})
for row in rows:
    category, name, capability, question, href, label = (
        row[k] for k in ("category", "name", "capability", "question", "source", "sourceLabel")
    )
    if not all(isinstance(field, str) and field.strip() for field in row.values()):
        sys.exit("Every card needs nonempty text.")
    url = urlsplit(href)
    if not (url.scheme == "https" and url.netloc and not url.username or
            not url.scheme and not url.netloc and url.path == "paper.html"):
        sys.exit(f"Unsupported source URL for {name}")
    category, name, capability, question, href, label = map(escape, (category, name, capability, question, href, label))
    cards.append((category, f'''<article class="comparison-card"><p class="label">{category}</p><h3>{name}</h3>
<dl><dt>Documented capabilities</dt><dd>{capability}</dd><dt>Question for a matched pilot</dt><dd>{question}</dd></dl>
<p><a href="{href}">{label} →</a></p></article>'''))
start, end = "<!-- comparison:start -->", "<!-- comparison:end -->"
text = out.read_text()
assert text.count(start) == text.count(end) == 1
before, rest = text.split(start)
_, after = rest.split(end)
groups = []
for category, pairs in groupby(cards, lambda v: v[0]):
    slug = "category-" + re.sub(r"[^a-z0-9]+", "-", category.lower()).strip("-")
    section_names.append(f'<a href="#{slug}">{category}</a>')
    groups.append(f'<section class="comparison-group" aria-labelledby="{slug}"><h3 id="{slug}">{category}</h3><div class="comparison-grid">' + "\n".join(card for _, card in pairs) + "</div></section>")
jump = '<nav class="links" aria-label="Competitor categories">' + " ".join(section_names) + "</nav>"
out.write_text(before + start + "\n" + jump + "\n" + "\n".join(groups) + "\n" + end + after)
