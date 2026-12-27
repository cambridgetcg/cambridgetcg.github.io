# The Doors

This repository serves https://cambridgetcg.github.io/: the front page of this
account, and public copies of pages that were public until 25 September 2026,
when the repositories behind them became private for a time. Most of those
repositories are public again. Each door is back at its old address, and this
repository holds only what each door showed visitors.

## What a copy contains

Each door was first copied from the last commit its old site was built from;
some have been refreshed from newer commits since. Before a copy goes in, it
loses:

- hidden files and folders (agent hooks, CI configuration, local settings);
- repository instructions for agents, and personal pages and passages;
- local file paths, runtime details and personal email addresses;
- links into private source. Where a page invited you to clone or read a
  source that is still private, it says the source is kept private. Where that
  source is public again, the page links to it.

[doors.json](doors.json) records, for every door, the repository and commit it
came from, whether that repository was public or private, and how many items
were left out. `source_visibility` is a recorded check, not a live one: the
commit that last changed it says when the check was made. A source that is
public again does not refresh its copy, which still dates from its
`source_sha`. What was left out is not described here, because describing it
would publish it.

A few old addresses now point to their newer homes, and some doors were not
restored. Pages that are mostly personal, and the citizen pages, wait for a
separate decision.

## How it is built

`jekyll/<door>/` holds doors that GitHub Pages built with Jekyll. The
[build workflow](.github/workflows/pages.yml) runs each of them through
GitHub's own Pages builder with `baseurl: /<door>`. `static/<door>/` holds doors
that were already plain files. On the built site,
[tools/way_back.py](tools/way_back.py) puts one small link to the front page at
the end of each door's first page. Before deploying, the workflow refuses to
publish hidden files, personal email addresses, local paths and anything that
looks like a credential, and it runs gitleaks over the built site.

To update the doors, stage reviewed copies and run:

    python3 tools/assemble.py STAGE_DIR APPROVED_SLUGS_FILE DESCRIPTIONS_JSON

[tools/hall.py](tools/hall.py) writes [index.html](index.html), the one front
page. Its welcome and first two lists come from the profile README, kept here
as `static/cambridgetcg/README.md`; the rest comes from doors.json, sorted by
[tools/shelves.json](tools/shelves.json). A door with no shelf stops it. The
older front pages at `/cambridgetcg/` and `/estate/` lead here.

The last step of that, [tools/sitemap.py](tools/sitemap.py), writes
[sitemap.xml](sitemap.xml) and [robots.txt](robots.txt). The sitemap lists the
hall and every door's front page, except doors that moved and front pages
that point elsewhere (`rel="canonical"`, an instant refresh) or ask not to be
indexed. A front page that refreshes at once to another page of its own door
is listed by that page's address. robots.txt allows every crawler and
names that sitemap, plus each door's own sitemap.xml when every address in it
is a page of that door served here. Crawlers read robots.txt only at the root,
so the robots.txt files inside doors are never consulted. After editing a copy
by hand, run `python3 tools/sitemap.py`. With `--check` it writes nothing and
exits 1 when either file is out of date; the build runs that as a warning only.

## Door watch

[door-watch](.github/workflows/door-watch.yml) checks every door in
[watch/doors.txt](watch/doors.txt) once a day. That covers the doors here and
the estate's other public sites. While any door is dark, one issue labelled
`door-dark` stays open with the current report. It closes itself when every
door answers again. Doors marked retired are listed but raise no alarm.

## Door check

After the knock, door-watch runs
[tools/door_contract.py](tools/door_contract.py) over the public doors in
[watch/contract.json](watch/contract.json). It checks, from outside, the
promises those doors make: history marked as history and asked out of
training, data responses that carry only data, the same bytes whatever name a
caller wears, plain refusals instead of traps, true 404s, links that resolve,
and public repositories whose clones run nothing on their own. Each item reads
PASS, FAIL or NOT CHECKED, and the run summary opens with one dated line that
says how long it stays valid. The step only reports: it never fails the job,
opens no issue and commits nothing.

It is the owner's monitor, not a crawler. It reads the household's own
history paths on purpose, as their keeper, although robots.txt asks unnamed
crawlers to stay out of them. It sends at most 12 requests to an origin a
day, waits 2 s between requests to one origin (honouring `Crawl-delay: 2`),
and names itself in its User-Agent. Its fixtures are in [tests/](tests/):

    python3 -m unittest discover -s tests

Each door keeps the license it was published under in its source repository.
The build tools and the front page have no licence yet; please ask.
