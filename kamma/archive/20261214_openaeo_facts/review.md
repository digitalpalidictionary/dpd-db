## Thread
- **ID:** 20261214_openaeo_facts
- **Objective:** Make DPD's own pages state its basic facts (page head, crawler
  files, help-site build and home page) so AI tools answer from them.

## Files Changed
- `exporter/webapp/site_facts.py` — new: DESCRIPTION, SITE_FACTS, JSON_LD, LLMS_TXT
- `exporter/webapp/main.py` — page-head globals, `canonical_url` on bare `/`, `/robots.txt` and `/llms.txt` routes
- `exporter/webapp/templates/home.html` — meta description, 5 Open Graph tags, canonical/`og:url` block, JSON-LD script
- `tests/exporter/webapp/test_site_facts.py` — new: fact-level asserts on LLMS_TXT and JSON_LD
- `tests/exporter/webapp/test_site_files.py` — new: TestClient asserts on the two routes and the page head
- `tests/exporter/webapp/test_asset_version.py`, `test_deep_link_pending.py`, `test_startup_template.py` — render calls pass `site`/`site_json_ld`
- `mkdocs.yaml` — site_url, site_description (quoted), site_author
- `docs/robots.txt` — new: Sitemap line
- `scripts/build/mkdocs_overrides/sitemap.xml` — new: stock template minus `lastmod`
- `docs/index.md`, `docs/install/dpd_app.md`, `docs/newsletters.md` — DPD-app links, "available" typo, https newsletter links
- `kamma/tech.md`, `kamma/threads/20261214_openaeo_facts/plan.md` — notes and verify records

## Findings
| # | Severity | Location | What | Why | Fix |
|---|----------|----------|------|-----|-----|
| 1 | nit | `exporter/webapp/site_facts.py` (independent review) | `LLMS_TXT` was built from the imported constants, while spec item 4 says "built once from `SITE_FACTS`" | Zero behaviour impact (same bytes); spec wording only | Fixed during review: `LLMS_TXT` now reads `SITE_FACTS[...]`; output unchanged, 11 tests pass |
| 2 | minor | `docs/index.md:9` (CodeRabbit) | Setup sentence names GoldenDict/MDict/DictTango; the DPD-app guide installs a standalone APK, so the sentence could state the app needs none of them | Copy clarity for new users | Not applied: spec item 7a pins "two link changes, no other wording" (owner decision, 2026-12-14). Owner may accept a wording change at finalize |
| 3 | unverified (CodeRabbit, docs scope) | `docs/robots.txt` | "Does the deployment build set `site_url`? The sitemap could be empty" | Reviewer read the committed `mkdocs.yaml` from GitHub main, which predates this thread | Invalid (stale source): the change adds `site_url`; the local build emits 80 `<loc>`, 0 `<lastmod>` in sitemap.xml and .gz |
| 4 | unverified (CodeRabbit, tests scope) | `tests/exporter/webapp/test_site_files.py` | "Importing `exporter.webapp.main` may fail at collection without production databases" | TestClient import loads the dictionary | Resolved: the same import is the established pattern (`test_permalink.py` and others); the webapp suite ran twice in this environment (247 passed, one pre-existing failure) |

No blocking or major findings.

## Fixes Applied
- Finding 1: `LLMS_TXT` now built from `SITE_FACTS` (spec item 4 literal);
  ruff and pyright clean on the file; `test_site_facts.py` +
  `test_site_files.py` pass (11 tests, exact-body assertions unchanged).
- Finding 2 left to the owner (spec-pinned wording), findings 3–4 resolved as
  stale/resolved above.

## Test Evidence
- `uv run pytest tests/exporter/webapp tests/tools/test_version.py -q` (whole
  webapp suite + version test, ~90 s) → 247 passed, 1 failed —
  `test_the_most_filters_allowed_run_within_the_budget`, pre-existing in the
  1.0 baseline (db-query budget timing), not this thread's code.
- `uv run pytest tests/exporter/webapp/test_site_facts.py
  tests/exporter/webapp/test_site_files.py -q` (the thread's own tests, after
  the review fix) → 11 passed.
- Independent reviewer re-ran 42 scoped tests → all pass; ruff check+format
  clean on all touched files; `yaml.safe_load` of `mkdocs.yaml` passes;
  sitemap override is byte-identical to the installed MkDocs 1.6.1 template
  minus the `lastmod` line.
- `uv run just typecheck` (pyrefly, repo-wide) → 0 errors; per-file pyright
  (tests via `--project /dev/null`) → 0 errors.
- CodeRabbit CLI `--agent --fresh`, three scopes (exporter/webapp, docs,
  tests/exporter/webapp, all `--include-untracked`) → completed; webapp 0
  findings, docs 1 minor + 1 unverified, tests 0 findings + 1 unverified.

## Not Verified
- Phase 4 live checks (live site after the owner's push and server update):
  owner-run by design.
- The full pytest suite outside `tests/exporter/webapp` and
  `tests/tools/test_version.py` was not re-run during review; the one failure
  observed there is documented as pre-existing.
- Live `https://dpdict.net` responses (robots.txt, sitemap, canonical) —
  verified locally via TestClient and the local `mkdocs build` only.
- Model answers / OpenAEO score change — recorded later as Phase 4.3, not a
  pass condition.

## Verdict
PASSED
- Review date: 2026-12-14
- Reviewer: independent subagent OpenaeoReview (magpie/group/workhorses:high) +
  CodeRabbit CLI (3 scopes); fixes applied by the implementing session
- Independence: full (separate-context reviewer for the spec/plan/diff audit);
  CodeRabbit external
