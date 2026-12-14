# Spec: DPD's public pages state their own facts (OpenAEO follow-up)

## Overview

An AI-visibility audit (OpenAEO free scan, 2026-12-14: 47 of 100) and a manual
re-check found that AI tools can reach every DPD page and already recommend DPD
for Pāḷi dictionary questions, but DPD's own pages do not state basic facts
about it. Sampled answers on 2026-12-14 (one model, six prompts): the licence
lost its NonCommercial clause in 1 of 2 answers, and 3 of 3 Android install
answers never mentioned the DPD Android app.

This thread makes DPD's own pages state those facts: in the page head, in two
crawler files, in the help-site build, and on the help-site home page. It does
not chase the audit's score. Four of its failing checks are for shop-style sites (price
markup, local-business details, reviews, directories) and do not apply.

## Current behaviour (verified 2026-12-14)

### Web app (`dpdict.net`, FastAPI, `exporter/webapp/`)

- `templates/home.html` has a `<title>` and nothing else that describes the
  page: no description, canonical, Open Graph or structured data (searched
  `exporter/webapp` for `og:` and `name="description"`: no hits).
- `/?q=gacchati` returns the page shell with an empty results box; script loads
  the entry afterwards. `/gd?search=gacchati` returns the entries in the HTML
  itself (185 KB, 11 entry blocks).
- `templates/welcome.html` (the front page) explains typing and says "Refresh
  the page if you experience any problems". It does not say what DPD is, that
  it is free, or its licence.
- `https://www.dpdict.net/` and `https://dpdict.net/` answer 200 with
  byte-identical HTML (73,930 bytes). Nothing redirects and no page says which
  is the real one.
- `http://www.dpdict.net/` and `http://dpdict.net/` answer 200 with the web
  server's placeholder page ("Apache2 Debian Default Page: It works", 10,701
  bytes), not the dictionary, and do not redirect to `https`. Two old
  newsletter links in `docs/newsletters.md` (lines 962 and 1180) point at
  `http://www.dpdict.net`, so they open that placeholder page. (Found by the
  devil's-advocate review, re-checked 2026-12-14.)
- `/gd?search=` renders `templates/home_simple.html`, whose head holds a
  `<title>` only.
- `templates/home.html` is rendered by three routes: `/`, `/bd` and
  `/search_html` (`main.py` line 208). `/search_html?q=gacchati` answers 200
  with the entries in the HTML (238 KB).
- Every route answers `HEAD` with 405 today (`curl -I https://www.dpdict.net/`).
- `tools/version.py` already holds a public description, `ABSTRACT`, used in
  `CITATION.cff` and `.zenodo.json`. It does not say "free", which is the
  fact AI answers lack, so the page head gets its own shorter string.
- `/robots.txt`, `/sitemap.xml`, `/llms.txt` answer 404 (JSON).
- The eight AI crawler user-agents (GPTBot, OAI-SearchBot, ClaudeBot,
  Claude-SearchBot, PerplexityBot, Googlebot, Bingbot, Applebot) all get 200.
- The footer shows v0.4.20261026; the newest release is v0.4.20261124 (GitHub
  API). The help pages already show 20261124. The server has not run its update
  since that release. No code is wrong.
- Address forms in the project (`docs/`, `README.md`, `tools/`,
  `exporter/webapp/templates`): `https://www.dpdict.net` 50 times,
  `https://dpdict.net` 8 times (the short entry links printed in citations),
  `http://www.dpdict.net` 2 times.
- `exporter/webapp/main.py` and `exporter/webapp/toolkit.py` pass `ruff check`,
  `ruff format --check` and `pyright` today (0 errors), so editing them brings
  no old lint debt.

### Help pages (MkDocs, `docs/`, built by `.github/workflows/static.yml`)

- `sitemap.xml` is empty on both hosts: 109 bytes, 0 addresses, unchanged since
  2025-03-28. Cause: `mkdocs.yaml` sets no `site_url`, and MkDocs then writes
  no page into the sitemap and no canonical link.
- No `site_description` or `site_author`, so pages carry no description.
- Two hosts serve the same bytes: `digitalpalidictionary.github.io` (GitHub
  Pages; 244 links in the project point there) and `docs.dpdict.net` (a
  once-a-day copy on the web server, added 2026-11-10). Neither marks the
  other.
- `docs/install/dpd_app.md` line 3 reads "avilable".
- `docs/index.md` (the help-site home page) names DictTango for Android
  (lines 3 and 9) and never the DPD app.
- `mkdocs.yaml` line 103 enables `navigation.instant`. Material loads a page in
  the background only for addresses listed in `sitemap.xml`; with the sitemap
  empty, it does nothing today. (Found by the second review, Material 9.7.7
  bundle.)

### Build test (2026-12-14)

First, two throwaway builds from one copy of `mkdocs.yaml`, differing only in three
lines (`site_url`, `site_description`, `site_author`), MkDocs 1.6.1 and
Material 9.7.7:

- Sitemap: 0 → 80 addresses. The stock template gives each one a change date
  equal to the build date, which the sitemap rules forbid (`lastmod` must be
  the page's own last change, sitemaps.org protocol).
- Canonical link on 80 pages; description and author on 81 (including the
  "not found" page).
- No other file differs between the two builds.
- A third throwaway build added `scripts/build/mkdocs_overrides/sitemap.xml`
  (the stock template minus its `lastmod` line). MkDocs takes the override
  from `custom_dir`: 80 addresses, 0 `lastmod`, in both `sitemap.xml` and
  `sitemap.xml.gz`.
- A `robots.txt` placed in `docs/` is copied to the site root (throwaway
  project; the news feed file already reaches the root the same way).
- `site_description` must be quoted: its value holds ": ", which YAML reads as
  a new key (`yaml.safe_load` raises `ScannerError`). Unquoted, `mkdocs build`
  fails, and in CI `scripts/build/docs_add_indexes.py` fails first, since it
  also reads `mkdocs.yaml`. Quoted, the build passes (second review).
- Once the sitemap holds addresses, `navigation.instant` switches on, on both
  help hosts (Material rewrites sitemap addresses to the current host). The
  only custom script, `docs/javascripts/pali_resources.js`, already re-runs on
  each page change (`document$`, lines 222-225).

## What it should do

### 1. Web app page head (`exporter/webapp/templates/home.html`)

Add, all from one description string:

- `<meta name="description">`
- `<link rel="canonical">` and `og:url`, both `https://www.dpdict.net/`, ONLY
  on the front page: route `/` with no query string. `/?q=<word>`, `/?tab=…`,
  `/bd` and `/search_html` carry neither (Open Graph defines `og:url` as the
  canonical address, so it follows the same rule). A future thread that makes
  entry pages readable is then not told to fold them into the front page. Any
  query string drops both, including tracking ones such as `?utm_source=`.
- Open Graph on every render of `home.html`: type `website`, site name,
  title, description.
- One JSON-LD block:

```json
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "Digital Pāḷi Dictionary",
  "alternateName": "DPD",
  "url": "https://www.dpdict.net/",
  "description": "<the description string>",
  "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
  "isAccessibleForFree": true,
  "author": {"@type": "Person", "name": "Bodhirasa Bhikkhu"},
  "sameAs": ["https://github.com/digitalpalidictionary/dpd-db"]
}
```

Description string (every clause is already published by DPD; hyphen as in
`ABSTRACT` and the README):

> Digital Pāḷi Dictionary (DPD) is a free Pāḷi-English dictionary with roots,
> compound breakdowns, inflected forms and examples from the Pāḷi canon.

The canonical address is `https://www.dpdict.net/`, the form the project uses
50 to 8. Decided by the owner, 2026-12-14.

### 2. Front page (`exporter/webapp/templates/welcome.html`): no change

A short factual block for the front page was drafted, and the owner declined
it (2026-12-14). The front page keeps its wording. The facts reach machines
through item 1 (page head) and item 3 (`llms.txt`) only.

### 3. Crawler files served by the app (two routes in `exporter/webapp/main.py`)

Both routes answer `GET` and `HEAD`.

`/robots.txt`, `text/plain`, cached one day:

```
User-agent: *
Allow: /
```

No `Sitemap:` line: this host has one real page and no sitemap. This file
changes no crawler's behaviour: a 404 already means "fetch anything" (RFC 9309,
§2.3.1.3). It is added because audits and some tools check for it.

`/llms.txt`, `text/plain`, cached one day. `{…}` are filled from the
constants in `tools/version.py` and `exporter/webapp/toolkit.py`:

```
# Digital Pāḷi Dictionary (DPD)

> A free Pāḷi-English dictionary with roots, compound breakdowns, inflected forms and examples from the Pāḷi canon. Made by {AUTHOR}. Non-commercial, {LICENSE}.

## Use it

- [Online dictionary]({WEBSITE}): search Pāḷi or English.
- [DPD app for Android (beta)]({DOCS}install/dpd_app/): a free APK, not from Google Play. Download it from https://github.com/digitalpalidictionary/dpd-flutter-app/releases/latest
- [All installation guides]({DOCS}install/): Windows, Mac, Linux, iOS (iPhone), Android, Kindle, Kobo, KOReader, Anki, Apple Dictionary, Chromebook and the browser extension.

## Facts

- Price: free. Every version of DPD (website, app and downloads) is free, for non-commercial use.
- Licence: {LICENSE} (https://creativecommons.org/licenses/by-nc-sa/4.0/): attribution, non-commercial use, share alike.
- DPD is revised every month. Cite the version you used: {DOCS}how_to_cite/
- Dictionary downloads (GoldenDict, MDict, Kindle and more): {LATEST_RELEASE}
- Source code and data: {GITHUB}

## Read an entry without running scripts

- https://dpdict.net/gd?search=<word> returns the matching entries as HTML, the format GoldenDict uses. Example: https://dpdict.net/gd?search=gacchati
```

### 4. One source for the facts (new `exporter/webapp/site_facts.py`)

The facts already live in two places: `tools/version.py` holds `AUTHOR`,
`WEBSITE`, `DOCS`, `GITHUB` and `LATEST_RELEASE`; `exporter/webapp/toolkit.py`
holds `LICENSE_NAME` and `LICENSE_URL`. A new small module imports from both
and adds only the description string. It holds:

- `SITE_FACTS`: the facts of items 1 and 3 as one dict of strings (name,
  short name, address, description, licence name and URL, author, docs
  address, source address, releases address, app releases address);
- `JSON_LD`: the JSON-LD block, its own constant so it keeps its nested type;
- `LLMS_TXT`: the `llms.txt` text, built once from `SITE_FACTS`.

The web app passes `SITE_FACTS` and `JSON_LD` to the templates as globals. No
template holds a second copy of these strings. (Placing this in
`tools/version.py` would make a release-version file import from the web app.
Some facts are already doubled between the two files, `LICENSE` vs
`LICENSE_NAME` and `LICENSE_HOLDER` vs `AUTHOR`; this thread adds no new
copy and leaves those alone.)

### 5. Help-site build (`mkdocs.yaml`, new `docs/robots.txt`, new sitemap override)

A new file `scripts/build/mkdocs_overrides/sitemap.xml`: the stock MkDocs
template with its `lastmod` line removed, so the sitemap carries no build date
posing as a page date.

Three lines at the top of `mkdocs.yaml`:

```yaml
site_url: https://digitalpalidictionary.github.io/
site_description: "Guides for the Digital Pāḷi Dictionary (DPD), a free Pāḷi-English dictionary: installation, features, feedback and how to cite."
site_author: Bodhirasa Bhikkhu
```

New file `docs/robots.txt`, one line:

```
Sitemap: https://digitalpalidictionary.github.io/sitemap.xml
```

GitHub Pages serves it at the root, so search engines find the sitemap.

`navigation.instant` stays on (owner, 2026-12-14); a live check covers it.

### 6. Duplicate help address

No change on the server. Item 5 puts the canonical link (the github.io
address) on every page of both hosts, because both serve the same files. That
link is the "the real page is over there" marker. The owner chose github.io as
the real address.

### 7. Android page typo and dead newsletter links

- `docs/install/dpd_app.md`: "avilable" → "available".
- `docs/newsletters.md` lines 962 and 1180: `http://www.dpdict.net` →
  `https://www.dpdict.net`.

### 7a. Help-site home page names the Android app (`docs/index.md`)

Decided by the owner, 2026-12-14. Two link changes, no other wording:

- Line 3: "…which runs on the web, in the
  [DPD app for Android (beta)](install/dpd_app.md), in GoldenDict, MDict, …"
- Line 9: `[Android](install/android_dicttango.md)` →
  `Android: [DPD app](install/dpd_app.md) or [DictTango](install/android_dicttango.md)`

### 7b. `/gd` stays as it is

`/gd` is the GoldenDict route. It already carries the licence line under the
entries (`LICENSE_HTML`) and the licence `Link` header. It gets no page-head
metadata in this thread; `llms.txt` only names it.

### 8. Server update (the owner runs it, once)

After review and the owner's push, the owner runs the documented update once,
so the site runs the new code and the current database: `just dpdict-push` on
the laptop, then `~/update-dpd.sh` on the server
(`scripts/server_dpdict/README.md`). The site is offline for a short time
during the restart.

## Assumptions & uncertainties

- VERIFIED: everything under "Current behaviour" and "Build test", by requests
  to the live site, by reading the named source files, and by the two throwaway
  builds.
- DECIDED BY THE OWNER: github.io is the real help-site address; the front
  page stays as it is (a short factual block was drafted and declined in the
  confirmation round).
- DECIDED BY THE OWNER: the real address of the web app is the `www` form.
- DECIDED BY THE OWNER: every version of DPD, the Android app included, is
  free and for non-commercial use (2026-12-14, in reply to the review's point
  that no page said the app itself is free).
- DECIDED BY THE OWNER: entry pages stay script-loaded; `llms.txt` points
  automated readers at `/gd` instead.
- REVIEWED: a read-only devil's-advocate review (2026-12-14) found six points;
  all six were checked against the live site and the source and are applied
  above (the APK's "free" now rests on the owner's statement, no build dates
  in the sitemap, the `http`
  placeholder page, canonical on the front page only, `/gd` out of scope,
  fact-level tests).
- DECIDED BY THE OWNER: the help-site home page names the DPD app for Android;
  `navigation.instant` stays on.
- REVIEWED AGAIN: a second read-only review of spec and plan on the
  power-houses model (2026-12-14) found 15 points. The real ones are applied:
  quoted `site_description`, `og:url` on the front page only, `/search_html`
  recorded, value-level Open Graph tests, the app's own releases address, no
  "iPad", baselines before edits, `HEAD` on the new routes, the cache header
  tested on both files, the instant-navigation effect recorded.
- KNOWN LIMIT: with no visible wording on the web app, a tool that reads only
  its visible text will not learn there that DPD is free or has an Android app.
  The help pages state both in visible text, and the web app states them in the
  page head and `llms.txt`.
- KNOWN VALUE (second review): Google reads only `name`, `url` and
  `alternateName` from `WebSite` markup; the other JSON-LD fields and the Open
  Graph tags shape link previews and other readers, not search results.
  `llms.txt` is read by few tools today. The help-site canonical, sitemap and
  description, the help home page link, and the web app's meta description
  carry most of the purpose.
- ASSUMED: the front page is the same at both `https` addresses, so one
  canonical is honest. Evidence: byte-identical HTML on both.
- ASSUMED: the help-site copy on the web server is served as plain files, with
  nothing adding headers. Evidence: identical bytes to GitHub Pages.
- NOT VERIFIED: that these changes raise the audit score or change model
  answers. Model answers are not repeatable. The plan records a before and
  after, but a different score is not a pass condition.
- KNOWN: the sitemap will also list the style guide page that is built but left
  out of the menu (`technical/style_guide_for_dpd_entries/`). It is already
  public today; the sitemap only makes it findable.
- KNOWN: the sitemap carries no change dates at all. MkDocs has no true
  per-page date without a git plugin; no date is better than a false one.

## Constraints

- Never modify `.env` or `.ini` files.
- No git commands, commits or pushes unless the owner asks.
- Committed files never hold a home-folder path with a user name, or a live
  server address.
- Public page copy states only what this spec states and what was tested.
- No mention of money beyond the word "free"; no donations, no paid plans.
- Other threads have uncommitted edits in this working tree (`gui2/data/`).
  This thread touches none of those files and stages nothing.
- No change to the web server's configuration: the owner has no root there
  through this thread, and nothing here needs it.
- A docs page keeps exactly one `#` heading.

## How we'll know it's done

Locally, after the code changes:

- A test asks the app for `/robots.txt` and `/llms.txt` and gets 200,
  `text/plain` and the one-day cache header on both. For `llms.txt` it asserts
  every fact, not just the first lines: the licence name and URL, the author,
  the docs install and app addresses, the app releases address, the dictionary
  releases address, "not from Google Play", the `/gd` example, no "iPad", and
  that no `{` placeholder is left.
- A test renders `/` and asserts each whole Open Graph tag with its value, the
  description and the canonical link (`https://www.dpdict.net/`); it parses
  the JSON-LD and asserts `license`, `isAccessibleForFree`, `author.name`,
  `url` and `sameAs`.
- A test renders `/?q=gacchati`, `/?tab=bd` and `/bd` and finds neither the
  canonical link nor `og:url`.
- `uv run mkdocs build`: `docs_site/sitemap.xml` holds one address per help
  page and no `lastmod`, and a built page holds the canonical link.

On the live site, after the owner's push and server update:

- `https://dpdict.net/robots.txt` and `/llms.txt` answer 200.
- The home page source holds the description, canonical link, Open Graph tags
  and JSON-LD.
- The footer shows the current release, not v0.4.20261026.
- `https://digitalpalidictionary.github.io/sitemap.xml` holds about 80
  addresses; `https://digitalpalidictionary.github.io/robots.txt` answers 200.
- A help page on each host holds the same canonical link.
- The Android page reads "available"; the help-site home page links the DPD
  app.
- On both help hosts: open Home, go to Pāḷi Resources through the menu; the
  device filter works and the back button returns to Home.

Recorded, not required:

- A second OpenAEO scan, and the same six questions put to a model.

## What's not included

- Entry pages readable without script (`/?q=` is empty until script runs). This
  is the largest remaining gap for AI tools that answer Pāḷi word questions.
  It changes how the page loads and how lookups are limited, so it needs its
  own thread.
- Visible wording on the front page (owner's choice, 2026-12-14).
- A sitemap for `dpdict.net`.
- Redirects from `http` to `https`, and from the bare form to `www`. These
  are web server settings, which this thread does not touch. The `http`
  placeholder page is a real fault for any visitor who types the address
  without `https`; it is reported to the owner as a separate server task.
- The 244 links that point at github.io, and the language links in the page
  head.
- Other help-site home page wording (only the two Android links change).
- A Wikidata item, a Wikipedia mention, app-store listings, GitHub's licence
  detection (today "NOASSERTION").
- `llms-full.txt`, FAQ or product structured data, Bing IndexNow, analytics.
- Any change to the dictionary data, the exporters, or the Android app.
