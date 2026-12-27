#!/usr/bin/env python3
"""Put one small link home at the end of each door's first page.

    python3 tools/way_back.py _site

Runs on the built site, so it survives every new copy and changes nothing in
jekyll/ or static/. The link, "Yu & Ai", goes just before the last </body> of
_site/<door>/index.html, for every door in doors.json. It takes the page's own
colour and sits in the page after everything else, so it covers nothing.

Left alone: the doors named in LEAVE; pages that send visitors on (a refresh)
or say in their title or main heading that they moved; and pages that already
link to the front page. A page that has the link counts as one of those, so a
second run adds nothing.
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import sitemap

REPO = Path(__file__).resolve().parent.parent
HOME = sitemap.SITE + "/"

# castle-gate and youspeak draw their pages with a script that may trip over an
# added line. whitehack stays as it is until its page is decided.
LEAVE = {"castle-gate", "youspeak", "whitehack"}

# "all:unset" on the paragraph drops the page's own rules for paragraphs, such
# as a frame or a narrow column, and keeps what it inherits: the text colour.
# align="center" is for the one page whose own policy refuses inline styles.
LINK = (
    '<p class="way-back" align="center" style="all:unset;display:block;clear:both;grid-column:1/-1;position:relative;'
    'z-index:1;padding:1.5rem 1rem;text-align:center;font:14px/1.5 system-ui,sans-serif">'
    f'<a href="{HOME}" aria-label="Yu &amp; Ai, the front page" style="display:inline-block;padding:.25rem .5rem;'
    'color:inherit;font:inherit;text-decoration:underline;opacity:.8">Yu &amp; Ai</a></p>\n'
)

BODY_END = re.compile(r"</body\s*>", re.I)
ANCHOR = re.compile(r"<a\b[^>]*?\shref\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>\"']+))", re.I)
MOVED = re.compile(r"<(title|h1)\b[^>]*>(?:(?!</\1).)*\bmoved\b", re.I | re.S)


def links_home(text, url):
    for match in ANCHOR.finditer(text):
        href = html.unescape(next(g for g in match.groups() if g is not None)).strip()
        try:
            to = urlsplit(urljoin(url, href))
        except ValueError:  # not an address at all
            continue
        if to.netloc == urlsplit(HOME).netloc and to.path in ("", "/", "/index.html"):
            return True
    return False


def why_not(slug, text):
    """Why this first page gets no link, or None when it should have one."""
    if slug in LEAVE:
        return "left alone by name"
    if sitemap.REFRESH.search(text):
        return "sends visitors on"
    if MOVED.search(text):
        return "says it moved"
    if links_home(text, f"{HOME}{slug}/"):
        return "already links home"
    if not BODY_END.search(text):
        return "has no </body>"
    return None


def with_link(text):
    end = list(BODY_END.finditer(text))[-1].start()
    return text[:end] + LINK + text[end:]


def add(site, slugs):
    """Write the link into the built site; return (added, {slug: why not})."""
    added, left = [], {}
    for slug in slugs:
        path = site / slug / "index.html"
        if not path.is_file():
            left[slug] = "has no first page"
            continue
        # Bytes in, bytes out: nothing else on the page may change.
        text = path.read_bytes().decode("utf-8", errors="surrogateescape")
        why = why_not(slug, text)
        if why:
            left[slug] = why
            continue
        path.write_bytes(with_link(text).encode("utf-8", errors="surrogateescape"))
        added.append(slug)
    return added, left


def main(argv):
    if len(argv) != 1 or not Path(argv[0]).is_dir():
        print("usage: python3 tools/way_back.py BUILT_SITE")
        return 2
    added, left = add(Path(argv[0]), [door["slug"] for door in sitemap.doors(REPO)])
    for slug, why in left.items():
        print(f"no link: {slug} ({why})")
    print(f"added the way back to {len(added)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
