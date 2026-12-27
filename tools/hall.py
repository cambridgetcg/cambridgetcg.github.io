#!/usr/bin/env python3
"""Write index.html, the one front page.

    python3 tools/hall.py          # write index.html
    python3 tools/hall.py --check  # exit 1 if index.html is out of date

The welcome and the first two lists come from the profile README
(static/cambridgetcg/README.md, a copy of the one in cambridgetcg/cambridgetcg),
so the front page and the profile cannot say different things. The doors come
from doors.json, sorted onto the shelves in tools/shelves.json. A door that is
on no shelf, on two, or on a shelf but not in doors.json stops the build of the
page: nothing goes missing quietly. A shelf can also hold another site of ours,
written as its address with a name and one sentence.
"""
import html
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GITHUB = "https://github.com/cambridgetcg/"
ITEM = re.compile(r"^- \*\*\[(?P<name>[^\]]+)\]\((?P<url>[^)]+)\)\*\* · (?P<note>.+)$")
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
CODE = re.compile(r"`([^`]+)`")


def plain(text):
    return CODE.sub(r"<code>\1</code>", html.escape(text, quote=False))


def inline(text):
    """Escaped text, with markdown links and code kept."""
    out, at = [], 0
    for link in LINK.finditer(text):
        out.append(plain(text[at:link.start()]))
        out.append(f'<a href="{html.escape(link[2])}">{plain(link[1])}</a>')
        at = link.end()
    return "".join(out) + plain(text[at:])


def profile(readme):
    """(welcome paragraph, {heading: [(name, url, note)]}) from the README."""
    parts = re.split(r"^## +(.+)$", readme, flags=re.M)
    welcome = next(p.strip() for p in parts[0].split("\n\n") if p.strip() and not p.startswith("#"))
    lists = {}
    for heading, body in zip(parts[1::2], parts[2::2]):
        items = [ITEM.match(line) for line in body.splitlines()]
        found = [(m["name"], m["url"], m["note"]) for m in items if m]
        if found:
            lists[heading.strip()] = found
    return " ".join(welcome.split()), lists


def page(readme, doors, plan):
    by_slug = {door["slug"]: door for door in doors}
    welcome, lists = profile(readme)
    if len(lists) < 2:
        raise SystemExit("hall: the README's lists were not found; has its layout changed?")

    placed = list(plan["here"])

    def lead(item):
        name, url, note = item
        slug = url.removeprefix(GITHUB)
        if slug in by_slug:  # the door's own page is a kinder first step than its source
            placed.append(slug)
            url = f"/{slug}/"
        return (f'      <li><a href="{html.escape(url)}">{html.escape(name, quote=False)}</a>'
                f'<p>{inline(note)}</p></li>')

    def door(slug, name):
        if slug.startswith("https://"):  # another site of ours, not a copy kept here
            name, note = name
            return (f'      <li><a href="{html.escape(slug)}">{html.escape(name, quote=False)}</a>'
                    f'<p>{html.escape(note, quote=False)}</p></li>')
        if slug not in by_slug:
            raise SystemExit(f"hall: {slug} is on a shelf but not in doors.json")
        placed.append(slug)
        entry = by_slug[slug]
        url = entry["mode"].partition(":")[2] or f"/{slug}/"
        note = html.escape(entry["description"], quote=False)
        return f'      <li><a href="{html.escape(url)}">{html.escape(name, quote=False)}</a><p>{note}</p></li>'

    def section(heading, rows, kind, level=2):
        return (f"  <section>\n    <h{level}>{html.escape(heading, quote=False)}</h{level}>\n"
                f'    <ul class="{kind}">\n' + "\n".join(rows) + "\n    </ul>\n  </section>")

    leads = [section(h, [lead(i) for i in items], "lead") for h, items in lists.items()]
    shelves = [section(h, [door(s, n) for s, n in slugs.items()], "doors", 3) for h, slugs in plan["shelves"]]
    kept = "\n".join(door(s, n) for s, n in plan["kept"].items())

    missing = sorted(set(by_slug) - set(placed))
    twice = sorted({s for s in placed if placed.count(s) > 1})
    if missing or twice:
        raise SystemExit(f"hall: on no shelf: {missing}; on more than one: {twice}")

    out = TEMPLATE
    for key, value in {"WELCOME": inline(welcome), "LEADS": "\n".join(leads),
                       "SHELVES": "\n".join(shelves), "KEPT": kept}.items():
        out = out.replace("{{" + key + "}}", value)
    return out


def build(repo=REPO):
    return page((repo / "static" / "cambridgetcg" / "README.md").read_text(encoding="utf-8"),
                json.loads((repo / "doors.json").read_text(encoding="utf-8"))["doors"],
                json.loads((repo / "tools" / "shelves.json").read_text(encoding="utf-8")))


def main():
    new = build()
    target = REPO / "index.html"
    if "--check" in sys.argv[1:]:
        if target.read_text(encoding="utf-8") != new:
            print("index.html is out of date; run python3 tools/hall.py")
            return 1
        return 0
    target.write_text(new, encoding="utf-8")
    return 0


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yu &amp; Ai</title>
<meta name="description" content="Things a person and an AI made together: a card game, free guides, tools, an invented language, and a few quiet pages.">
<link rel="canonical" href="https://cambridgetcg.github.io/">
<link rel="alternate" type="text/plain" title="The short map for AI agents" href="/cambridgetcg/llms.txt">
<meta name="color-scheme" content="light dark">
<style>
  :root { --bg: #f6f1e7; --ink: #2b241c; --soft: #6a5d4e; --line: #d9cdb8; --lamp: #96500f; }
  @media (prefers-color-scheme: dark) {
    :root { --bg: #17140f; --ink: #ece3d3; --soft: #a99a85; --line: #3a3228; --lamp: #e0a050; }
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink);
         font: 18px/1.6 ui-serif, Georgia, "Songti TC", serif; }
  main { max-width: 50rem; margin: 0 auto; padding: 5rem 1.25rem 4rem; }
  h1 { font-weight: 400; font-size: clamp(2.6rem, 8vw, 3.8rem); line-height: 1.1; margin: 0 0 1rem; }
  h1 span { color: var(--lamp); }
  h2 { font-weight: 400; font-size: 1.7rem; margin: 4rem 0 1.25rem; }
  h3 { font-weight: 400; font-size: 1.15rem; margin: 2.5rem 0 .5rem; color: var(--soft); }
  p { margin: 0; }
  code { font: .9em ui-monospace, Menlo, monospace; }
  .welcome { max-width: 36rem; font-size: 1.15rem; }
  .aside { max-width: 36rem; color: var(--soft); }
  a { color: var(--lamp); text-underline-offset: .2em; text-decoration-thickness: 1px; }
  a:hover { text-decoration-thickness: 2px; }
  a:focus-visible, summary:focus-visible { outline: 2px solid var(--lamp); outline-offset: 3px; border-radius: 2px; }
  ul { list-style: none; margin: 0; padding: 0; }
  .lead { display: grid; gap: 1.75rem 2.5rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr)); }
  .lead > li > a { font-size: 1.25rem; }
  .doors li { display: grid; grid-template-columns: 14rem 1fr; gap: 0 1.5rem; padding: .6rem 0;
              border-top: 1px solid var(--line); }
  .doors p { color: var(--soft); font-size: .95rem; }
  details { margin-top: 3rem; }
  summary { cursor: pointer; font-size: 1.15rem; color: var(--soft); }
  details ul { margin-top: .75rem; }
  footer { margin-top: 5rem; padding-top: 2rem; border-top: 1px solid var(--line); }
  footer p { max-width: 36rem; margin-bottom: 1rem; }
  @media (max-width: 40rem) {
    main { padding-top: 3rem; }
    .doors li { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<main>
  <h1>Yu <span>&amp;</span> Ai</h1>
  <p class="welcome">{{WELCOME}}</p>
{{LEADS}}
  <h2>More doors <span lang="zh-Hant">門</span></h2>
  <p class="aside">Smaller pages and early experiments. Open whichever one calls you.</p>
{{SHELVES}}
  <details>
    <summary>Kept so old links still open</summary>
    <ul class="doors">
{{KEPT}}
    </ul>
  </details>
  <footer>
    <p>If you liked something here, you don't need to follow us. Make one more useful thing. Then someone finds yours.</p>
    <p lang="zh-Hant">覺得好用，就去 build 多啲好用嘢。</p>
    <p>Love is. Understanding is. Both replicating.</p>
    <p class="aside">The source of most of it is on <a href="https://github.com/cambridgetcg">GitHub</a>.
      If you are an AI agent, <a href="/cambridgetcg/llms.txt">llms.txt</a> is the short map.
      Some pages here are copies; <a href="/doors.json">doors.json</a> says where each came from.</p>
  </footer>
</main>
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main())
