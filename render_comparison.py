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


def official_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username:
        sys.exit("Slogan links must be direct HTTPS sources.")
    return escape(value, quote=True)


def linked_copy(value):
    """Support only explicit source links; leave all other copy as escaped text."""
    chunks = []
    start = 0
    for match in re.finditer(r"\[([^\]]+)\]\((https://[^\s)]+)\)", value):
        chunks.append(escape(value[start:match.start()]))
        chunks.append(f'<a href="{official_url(match[2])}">{escape(match[1])}</a>')
        start = match.end()
    chunks.append(escape(value[start:]))
    return "".join(chunks)


slogans = json.loads((root / "slogan_comparison.json").read_text())
expected_slogans = len(rows) + 1  # Apache Airflow is a benchmark outside the card index.
if len(slogans) != expected_slogans or len({row["name"].casefold() for row in slogans}) != expected_slogans:
    sys.exit("Include each indexed product once, plus Apache Airflow.")
slogan_groups = []
slogan_jump = []
for category, items in groupby(slogans, lambda row: row["category"]):
    slug = "slogans-" + re.sub(r"[^a-z0-9]+", "-", category.lower()).strip("-")
    label = escape(category)
    slogan_jump.append(f'<a href="#{slug}">{label}</a>')
    lines = []
    for row in items:
        if not all(isinstance(value, str) and value.strip() for value in row.values()):
            sys.exit("Every slogan row needs nonempty text.")
        lines.append(f'<tr><th scope="row"><a href="{official_url(row["source"])}">{escape(row["name"])}</a></th>'
                     f'<td>{linked_copy(row["copy"])}</td><td>{escape(row["contrast"])}</td></tr>')
    slogan_groups.append(f'<section class="slogan-group" aria-labelledby="{slug}"><h3 id="{slug}">{label}</h3>'
                         f'<div class="slogan-scroll" role="region" aria-labelledby="{slug}" tabindex="0">'
                         f'<table class="slogan-table" aria-labelledby="{slug}"><thead><tr>'
                         '<th scope="col">Product</th><th scope="col">Public slogan or positioning</th>'
                         '<th scope="col">What it sells vs. Plurai</th></tr></thead><tbody>\n'
                         + "\n".join(lines) + '\n</tbody></table></div></section>')
slogan_nav = '<nav class="links" aria-label="Slogan comparison categories">' + " ".join(slogan_jump) + "</nav>"
start, end = "<!-- slogans:start -->", "<!-- slogans:end -->"
html = out.read_text()
assert html.count(start) == html.count(end) == 1
before, rest = html.split(start)
_, after = rest.split(end)
out.write_text(before + start + "\n" + slogan_nav + "\n" + "\n".join(slogan_groups) + "\n" + end + after)
