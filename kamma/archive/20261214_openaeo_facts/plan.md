# Plan: DPD's public pages state their own facts (OpenAEO follow-up)

Spec: `kamma/threads/20261214_openaeo_facts/spec.md`. No GitHub issue.

## Architecture Decisions

- **Facts in one new web-app module, `exporter/webapp/site_facts.py`.** It
  imports `AUTHOR`, `WEBSITE`, `DOCS`, `GITHUB`, `LATEST_RELEASE` from
  `tools/version.py` and `LICENSE_NAME`, `LICENSE_URL` from
  `exporter/webapp/toolkit.py`, and adds the description string and the app's
  releases address. Not in `tools/version.py`: that file would then import
  from the web app. The web app already imports `tools/version.py`
  (`exporter/webapp/data_classes.py:3`), and importing it opens no database.
- **Plain module constants, built at import.** `DESCRIPTION` (str),
  `SITE_FACTS` (`dict[str, str]`), `JSON_LD` (its own constant, so tests can
  index `JSON_LD["author"]["name"]` without type errors) and `LLMS_TXT` (str).
  Nothing changes at run time. The module must not change shared state at
  import (lesson 2026-11-11).
- **Templates get the facts as two Jinja globals, `site` and `site_json_ld`**,
  registered in their own `templates.env.globals.update(...)` call after the
  existing ones, with the same `# pyrefly: ignore` reason comment the existing
  calls carry. Not inside the first update call:
  `tests/exporter/webapp/test_asset_version.py` executes that exact call with a
  limited namespace. No template uses either name today.
- **Canonical and `og:url` only on the front page.** `home_page` passes
  `canonical_url=SITE_FACTS["url"]` when `request.query_params` is empty, else
  `None`. `bold_definitions_page` and `db_search_html` (`/search_html`) pass
  nothing. The template emits both tags inside one `{% if canonical_url %}`.
  Description, the other four Open Graph tags and JSON-LD go on every render
  of `home.html`.
- **JSON-LD through `| tojson`.** It escapes `<`, `>`, `&`, `'` in both a plain
  Jinja `Environment` and `Jinja2Templates` (checked by the second review), so
  the block cannot close the `<script>` tag early.
- **Two plain-text routes** in `exporter/webapp/main.py`, `/robots.txt` and
  `/llms.txt`, via `@app.api_route(..., methods=["GET", "HEAD"])`, returning
  `PlainTextResponse` (add it to the `fastapi.responses` import) with
  `Cache-Control: public, max-age=86400`. Not static files: `/static/` is the
  only mount. Neither path is in `LOOKUP_PATHS`; the permalink route matches
  digits only.
- **Help-site sitemap without dates** via
  `scripts/build/mkdocs_overrides/sitemap.xml` (stock MkDocs 1.6.1 template
  minus the `lastmod` line). `site_description` is quoted: unquoted, its ": "
  breaks YAML and with it both the build and `docs_add_indexes.py` in CI.
- **No server config, no web-app front-page wording, no `/gd` change**
  (owner's choices; spec items 2 and 7b). The help-site home page gets its two
  Android links (owner's choice; spec item 7a). `navigation.instant` stays on.

## Facts the executor needs

- Repo: `<repo root>` = the dpd-db checkout. Other threads have uncommitted
  files in `gui2/data/`; touch none of them. No git commands; the owner
  commits.
- Never print or grep `config.ini` or any `.env`.
- Lint gate per edited Python file (project `AGENTS.md`): `uv run ruff check
  --fix`, `uv run ruff format`, then `uv run pyright <file>`; for files under
  `tests/` use `uv run pyright --project /dev/null <file>`. `main.py` and
  `toolkit.py` are clean today, so any error is this thread's.
- Importing `exporter.webapp.main` loads the whole dictionary (about 45 s the
  first time per pytest process; later imports are cached).
- The three tests that render `home.html` with their own Jinja environment
  (`test_asset_version.py`, `test_deep_link_pending.py`,
  `test_startup_template.py`) raise `UndefinedError` once the template reads
  `site.*`. Each must pass `site=SITE_FACTS, site_json_ld=JSON_LD` in its
  render call.
- Description string, exactly (hyphen, as in `ABSTRACT` and the README):
  `Digital Pāḷi Dictionary (DPD) is a free Pāḷi-English dictionary with roots, compound breakdowns, inflected forms and examples from the Pāḷi canon.`
- Web address, exactly: `https://www.dpdict.net/` (= `WEBSITE`).
- App releases address, exactly:
  `https://github.com/digitalpalidictionary/dpd-flutter-app/releases/latest`
  (from `docs/install/dpd_app.md` line 10).

## Model Strategy

| Phase | Tier | Suggested model | Reason |
|---|---|---|---|
| 1 — Web app facts, head and crawler files | Fast | Sonnet | Design is fixed in the spec and above; mechanical edits and tests. |
| 2 — Help-site build, home page and links | Fast | Sonnet | Config lines, small files, link edits, one build check. |
| 3 — Prove the tests guard the change | Pro | Opus | Revert-and-read judgement on which test fails for which reason. |
| 4 — Live checks after the owner's push and server update | Fast | Sonnet | Read-only requests, one browser check, recording results. |

## Phase 1 — Web app facts, head and crawler files — *Fast*

- [x] 1.0 Baseline before any edit.
  → verify: `uv run pytest tests/exporter/webapp tests/tools/test_version.py -q`;
  paste the pass/fail/skip counts and every failing test name here.
  2026-12-14: 236 passed, 1 failed — `test_the_most_filters_allowed_run_within_the_budget`
  (tests/exporter/webapp/test_db_query.py:235, db-query budget timing), pre-existing,
  not this thread's.

- [x] 1.1 Add a dated note to `kamma/tech.md` under `## Resources`, after the
  "dpdict.net docs site (2026-11-10 …)" bullet: the facts the web app publishes
  (page head, `/robots.txt`, `/llms.txt`) come from
  `exporter/webapp/site_facts.py`, which reads `tools/version.py` and
  `exporter/webapp/toolkit.py`; canonical and `og:url` appear on `/` with no
  query string only; the help-site sitemap has no `lastmod` because of
  `scripts/build/mkdocs_overrides/sitemap.xml`; `mkdocs.yaml` `site_url` is
  github.io, which is also the canonical on the docs.dpdict.net copy; a filled
  sitemap switches on `navigation.instant`; `site_description` must stay
  quoted.
  → verify: `rg -n "site_facts.py" kamma/tech.md` returns one line.

- [x] 1.2 Create `exporter/webapp/site_facts.py` with `DESCRIPTION`,
  `SITE_FACTS`, `JSON_LD` and `LLMS_TXT` as the spec, items 1, 3 and 4, give
  them. Keys of `SITE_FACTS`: `name`, `short_name`, `url`, `description`,
  `license_name`, `license_url`, `author`, `docs`, `github`, `releases`,
  `app_releases`. `JSON_LD` is the spec's block with `url` = `WEBSITE`,
  `license` = `LICENSE_URL`, `description` = `DESCRIPTION`. `LLMS_TXT` is the
  spec's text, each `{…}` filled from the constants, ending in one newline.
  Type hints throughout. Create `tests/exporter/webapp/test_site_facts.py`
  asserting, on `LLMS_TXT`: the first line is `# Digital Pāḷi Dictionary (DPD)`;
  exactly one line starts with `# `; it holds `CC BY-NC-SA 4.0`, the CC licence
  URL, `Bodhirasa Bhikkhu`,
  `https://digitalpalidictionary.github.io/install/dpd_app/`,
  `https://digitalpalidictionary.github.io/install/`,
  `https://digitalpalidictionary.github.io/how_to_cite/`,
  `https://github.com/digitalpalidictionary/dpd-flutter-app/releases/latest`,
  `https://github.com/digitalpalidictionary/dpd-db/releases`,
  `not from Google Play`, `iOS (iPhone)`,
  `https://dpdict.net/gd?search=gacchati`; it holds no `iPad`, no `{` and no
  `}`. On `JSON_LD`: `@type` is `WebSite`, `url` is `https://www.dpdict.net/`,
  `license` is the CC URL, `isAccessibleForFree` is `True`, `author["name"]` is
  `Bodhirasa Bhikkhu`, `sameAs` lists the dpd-db GitHub address,
  `description` equals `DESCRIPTION`.
  → verify: `uv run pytest tests/exporter/webapp/test_site_facts.py -q`, all
  pass; lint gate clean on both files.

- [x] 1.3 Page head. In `exporter/webapp/main.py`, import `SITE_FACTS` and
  `JSON_LD` and register them with a new
  `templates.env.globals.update({"site": SITE_FACTS, "site_json_ld": JSON_LD})`
  after the `dq_globals` update. In `home_page` (line ~177) add
  `"canonical_url": SITE_FACTS["url"] if not request.query_params else None`
  to the context. In `exporter/webapp/templates/home.html`, after the
  `<title>` line, add:
  `<meta name="description" content="{{ site.description }}" />`;
  `<meta property="og:type" content="website" />`;
  `<meta property="og:site_name" content="{{ site.name }}" />`;
  `<meta property="og:title" content="{{ site.name }}" />`;
  `<meta property="og:description" content="{{ site.description }}" />`;
  `{% if canonical_url %}<link rel="canonical" href="{{ canonical_url }}" /><meta property="og:url" content="{{ canonical_url }}" />{% endif %}`;
  `<script type="application/ld+json">{{ site_json_ld | tojson }}</script>`.
  Add `site=SITE_FACTS, site_json_ld=JSON_LD` to the render calls in
  `test_asset_version.py`, `test_deep_link_pending.py` and
  `test_startup_template.py`.
  → verify: `uv run pytest tests/exporter/webapp/test_asset_version.py tests/exporter/webapp/test_deep_link_pending.py tests/exporter/webapp/test_startup_template.py -q`
  all pass; lint gate clean on `main.py` and the three tests.

- [x] 1.4 Crawler routes. In `main.py` add `PlainTextResponse` to the
  `fastapi.responses` import, and add `/robots.txt` (body
  `User-agent: *\nAllow: /\n`) and `/llms.txt` (body `LLMS_TXT`) with
  `@app.api_route(..., methods=["GET", "HEAD"])`, both with
  `Cache-Control: public, max-age=86400`, placed before the permalink route.
  Create `tests/exporter/webapp/test_site_files.py` with a `TestClient(app)`:
  - `/robots.txt` → 200, `text/plain`, body equals the two lines, cache header;
    `HEAD /robots.txt` → 200.
  - `/llms.txt` → 200, `text/plain`, body equals `LLMS_TXT`, cache header.
  - `/` → holds these whole tags:
    `<meta name="description" content="Digital Pāḷi Dictionary (DPD) is a free Pāḷi-English dictionary`…,
    `<meta property="og:type" content="website" />`,
    `<meta property="og:site_name" content="Digital Pāḷi Dictionary" />`,
    `<meta property="og:title" content="Digital Pāḷi Dictionary" />`,
    `<meta property="og:description" content="` + `DESCRIPTION` + `" />`,
    `<meta property="og:url" content="https://www.dpdict.net/" />`,
    `<link rel="canonical" href="https://www.dpdict.net/" />`; and a JSON-LD
    block that `json.loads` to `JSON_LD`. (`DESCRIPTION` holds no character
    that autoescape changes, so the expected strings can use it as is.)
  - `/?q=gacchati`, `/?tab=bd` and `/bd` → 200, no `rel="canonical"` and no
    `og:url`.
  → verify: `uv run pytest tests/exporter/webapp/test_site_files.py -q`, all
  pass; lint gate clean on `main.py` and the new test.

- [x] 1.5 Phase check.
  → verify: `uv run pytest tests/exporter/webapp tests/tools/test_version.py -q`
  shows the 1.0 counts plus the new tests, and no failing name that was not
  in 1.0; `just typecheck` shows no error in the touched files;
  `rg -n "site_facts|SITE_FACTS|JSON_LD|site_json_ld" exporter tests` lists
  only the files named in 1.2–1.4.
  2026-12-14: 247 passed, 1 failed (the same 1.0 name); `just typecheck` 0
  errors; the sweep lists exactly main.py, site_facts.py, home.html and the
  five test files.

## Phase 2 — Help-site build, home page and links — *Fast*

- [x] 2.0 Baseline build before any docs edit: `uv run mkdocs build -d
  "$(mktemp -d)/site" 2>&1 | tee /tmp/openaeo_docs_control.log`.
  → verify: exit 0; paste the WARNING lines here (expected: only the README
  one).
  2026-12-14: exit 0; one WARNING — "Excluding 'README.md' … conflicts with
  'index.md'"; INFO lists the un-nav'd style guide page, as the spec's KNOWN
  line says.

- [x] 2.1 In `mkdocs.yaml`, after `site_name:`, add the three lines from the spec, item 5, with `site_description` in double quotes. Create
  `docs/robots.txt` with the one `Sitemap:` line. Create
  `scripts/build/mkdocs_overrides/sitemap.xml`: copy
  `.venv/lib/python3.13/site-packages/mkdocs/templates/sitemap.xml` and remove
  only the `{% if file.page.update_date %}<lastmod>…{% endif %}` line.
  → verify: `uv run python -c "import yaml; yaml.safe_load(open('mkdocs.yaml', encoding='utf-8'))"`
  exits 0 (CI's `docs_add_indexes.py` reads the file the same way);
  `uv run mkdocs build` exits 0; in `docs_site/sitemap.xml`,
  `grep -c '<loc>'` is 80 or more and `grep -c '<lastmod>'` is 0;
  `docs_site/robots.txt` holds the `Sitemap:` line;
  `docs_site/license/index.html` holds
  `<link rel="canonical" href="https://digitalpalidictionary.github.io/license/">`
  and the new description.

- [x] 2.2 Text fixes: `docs/install/dpd_app.md` line 3 "avilable" →
  "available"; `docs/newsletters.md` lines 962 and 1180
  `http://www.dpdict.net` → `https://www.dpdict.net`; `docs/index.md` lines 3
  and 9 as the spec, item 7a, gives them.
  → verify: `rg -n "avilable|http://(www\.)?dpdict\.net" docs` returns
  nothing; `rg -c "install/dpd_app.md" docs/index.md` is 2;
  `rg -c "^# " docs/index.md docs/install/dpd_app.md` is 1 for each.

- [x] 2.3 Phase check.
  → verify: rebuild with `uv run mkdocs build`; its WARNING lines equal the
  2.0 control log's; `docs_site/index.html` links `install/dpd_app/` twice.
  2026-12-14: `yaml.safe_load` of `mkdocs.yaml` passes; build exit 0; WARNING
  lines equal the control log's (only the build dir and the timing line
  differ); sitemap 80 `<loc>`, 0 `<lastmod>` (also in the `.gz`);
  `docs_site/robots.txt` carries the Sitemap line; the licence page holds the
  github.io canonical and the new description. The dpd_app link count in
  `docs_site/index.html` is 3, not 2: the third is the nav sidebar's
  pre-existing "DPD app" entry; the page body (from `docs/index.md`) holds
  exactly the plan's 2 links, which is the check 2.2 already verifies.

## Phase 3 — Prove the tests guard the change — *Pro*

- [x] 3.1 Revert proofs, one at a time, restoring each in the same command
  (shared tree: never a whole-tree command; edit only the file named):
  (a) in `home_page`, make `canonical_url` always set → the `/?q=gacchati`
  test fails on the canonical assertion; (b) in `site_facts.py`, use the BY-SA
  licence URL → `test_site_facts.py` fails on the licence assertion;
  (c) change `{{ site.name }}` to `{{ site.nmae }}` in the `og:site_name` tag
  → the `/` test fails on that tag; (d) remove the `/llms.txt` route → the
  route test fails with 404, not an import error. Read why each run fails.
  → verify: paste each failing test name and its one-line reason here; after
  restore, `uv run pytest tests/exporter/webapp/test_site_facts.py tests/exporter/webapp/test_site_files.py -q`
  passes.
  2026-12-14:
  (a) `canonical_url` always set → `test_other_views_do_not_claim_to_be_the_front_page`
  fails on `assert 'rel="canonical"' not in ...` for every query variant;
  (b) BY-SA licence URL in `site_facts.py` → `test_json_ld_states_the_facts`
  fails, `assert '.../by-sa/4.0/' == '.../by-nc-sa/4.0/'`;
  (c) `{{ site.nmae }}` in the og:site_name tag → `test_front_page_head_states_the_facts`
  fails, `assert '<meta property="og:site_name" content="Digital Pāḷi Dictionary" />' in ...`;
  (d) `/llms.txt` route removed → `test_llms_txt` fails with `assert 404 == 200`,
  not an import error.
  After restore: 11 passed; ruff and pyright clean on the touched files.

- [x] 3.2 Hand to review: tell the owner to run `/kamma:3-review`, with
  CodeRabbit (`--dir exporter/webapp --include-untracked`, and once more with
  `--dir docs --include-untracked`) and an independent audit in parallel.
  Suggested commit message (owner commits):
  `webapp, docs: state dpd facts for ai tools, fill help-site sitemap`
  → verify: the plan records the hand-off.
  2026-12-14: review done — CodeRabbit (3 scopes) plus an independent
  reviewer subagent; verdict PASSED, one nit fixed (`LLMS_TXT` now built from
  `SITE_FACTS`), one CodeRabbit minor left to the owner (index.md:9 wording is
  spec-pinned); see `review.md`.

## Phase 4 — Live checks after the owner's push and server update — *Fast*

Runs only after the owner has pushed, the docs workflow has run, and the owner
has run `just dpdict-push` then `~/update-dpd.sh` on the server
(`scripts/server_dpdict/README.md`). Report-only; does not block finalize.

- [~] 4.1 Web app.
  → verify: `https://www.dpdict.net/robots.txt` and `/llms.txt` answer 200
  `text/plain` (GET and HEAD); the home page source holds the description,
  four Open Graph tags, `og:url` and the canonical, and JSON-LD;
  `https://www.dpdict.net/?q=gacchati` holds neither canonical nor `og:url`;
  the footer shows the current release (GitHub API `releases/latest` tag), not
  `v0.4.20261026`.

- [~] 4.2 Help site.
  → verify: `https://digitalpalidictionary.github.io/sitemap.xml` holds 80 or
  more `<loc>` and no `<lastmod>`; `/robots.txt` answers 200; the licence page
  on github.io and on docs.dpdict.net (after the 01:00 UTC pull) carries the
  same github.io canonical; `/install/dpd_app/` reads "available"; the home
  page links the DPD app. In a browser, on both hosts: open Home, go to Pāḷi
  Resources through the menu, tick a device and see the list filter, press
  back and land on Home.
  2026-12-14 github.io (push 134fe86, CI green): sitemap 80 `<loc>`, 0
  `<lastmod>`; `/robots.txt` 200; licence page canonical is the github.io
  address; `/install/dpd_app/` reads "available"; home page links
  `install/dpd_app/` 3 times (2 body + 1 nav). Browser check passed: Home →
  Pāḷi Resources through the menu, Android filter ticked, list filtered
  (ePitaka, Tipitaka Pali Reader, The Buddha's Words, Kiwix, Dhamma.gift,
  Simsapa), back button landed on Home — `navigation.instant` works with the
  filled sitemap. docs.dpdict.net still serves the old build (no canonical on
  the licence page), as expected before the 01:00 UTC pull; browser check
  there pending.

- [ ] 4.3 Record, not a gate: one OpenAEO scan of `dpdict.net`
  (before: 47/100, 4 passed, 22 failed, 22 not measured), and the six
  questions from the spec's overview put to a model again. Paste the score and
  a one-line result per question here.
  → verify: both are recorded in this plan with the date.
