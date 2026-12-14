## Thread
- **ID:** 20261214_webapp_tester_fixes
- **Objective:** Fix the webapp problems that the AI testers found on dpdict.net (tap size, focus ring, phone header, tooltips, result rows, welcome line, help box).

## Files Changed
- `exporter/webapp/static/home.css` — sizes, focus ring, tooltip rules, phone header, help table, help-box position.
- `exporter/webapp/static/app.js` — the script-built welcome text gets the description line.
- `exporter/webapp/static/dpd.js` — an opened section scrolls into view.
- `exporter/webapp/templates/home.html` — link names and `rel`, help box as a table, `DPD_DESCRIPTION` global.
- `exporter/webapp/templates/welcome.html` — description line.
- 12 `*_summary.html` — arrow link hidden from screen readers and the Tab key.
- `.gitignore` — tester run folders.
- `tests/exporter/webapp/test_startup_template.py`, `tests/exporter/webapp/test_summary_templates.py` — new checks.

## Findings
Reviewers: independent Claude agent (zero memory), CodeRabbit (free CLI plan), omp reviewer on `magpie/group/powerhouses-no-claude`.
| # | Severity | Location | What | Why | Fix |
|---|----------|----------|------|-----|-----|
| 1 | blocking | `app.js` start message | The welcome line vanished after load (the script rewrites the text). | F8 did not work in the live page. | Fixed: line added via `window.DPD_DESCRIPTION`; test added; seen in a browser. |
| 2 | major | `home.css` tooltip rules | The Database Query "fetch all fields" help (a label) lost its tooltip. | Only explanation of that option. | Fixed: `label.help` hover and focus rules; hover, away and keyboard checked in a browser. |
| 3 | minor | `home.html` envelope and RSS links | Named tabs lack the implied `noopener`. | The opened page could navigate the DPD tab. | Fixed: `rel="noopener"`. |
| 4 | minor | `home.css` | No focus ring on the settings switches (invisible checkbox). | F2 not met there. | Fixed: ring on the slider. |
| 5 | nit | `home.css` | Help-box rule only at 576px; cut off at 577–750px. | Same cut-off on narrow windows. | Fixed: rule moved into the 750px block; checked at 448, 700, 1280px. |
| 6 | minor | `home.css` language menu | Focus ring 1.96:1 on the menu colour. | Contrast. | Declined: the menu opens only by mouse click on an icon the keyboard cannot reach. |
| 7 | nit | `home.html` | Table inside a button is invalid HTML. | Strictness only; works in all browsers. | Declined. |
| 8 | minor | `dpd.js` | Scroll also runs on summary buttons. | Does nothing when in view; follows the spec. | Declined. |
| 9 | — | CodeRabbit on `welcome.html` | Unverified: is `site` always set? | — | Refuted: `site` is a Jinja global for every render, and `home.html` already reads it on every render. |

## Fixes Applied
- Findings 1–5 as above. The post-fix code was checked by the implementer only; no second review of the fixes.

## Test Evidence
- `uv run pytest tests/exporter/webapp/` (scope: whole webapp test folder, 233 tests) → 232 passed, 1 failed: `test_db_query.py::test_the_most_filters_allowed_run_within_the_budget`, a time-budget test that fails under machine load and reads no changed file.
- `uv run pytest tests/` (scope: whole repo, run before the review fixes) → 3421 passed, 2 failed, both load-timing tests (`test_db_query.py` one above and `tests/tools/test_tipitaka_db_deadline.py`), neither reads a changed file.
- `just typecheck` (scope: whole repo) → 0 errors. `ruff` and `pyright` on both test files → clean.
- Measurements on a local server in desktop Chrome and phone-sized WebKit, light and dark (`artifacts/measure/*/measure.json`): tabs 28px, other targets 24px, all four tabs on screen at 320 and 375px, focus ring solid 2px.
- Seven replay tests against the local server (`artifacts/replay_compare.md`): the size checks that run locally now read "bug fixed".
- Owner phone test on a Pixel 8 Pro (upright): header, tooltips and the help table confirmed by the owner.
- Revert proof: summary and welcome tests fail when their change is removed (before the review fixes). Not done for the new `app.js` string test.

## Not Verified
- Envelope and RSS tab reuse on a phone (owner could not tell). iOS Safari not tested at all.
- GoldenDict: the owner's export uses the shared identity style file and its own script, so none of these changes reach it; the `/gd` online route was not tried.
- Phone held sideways: owner decided not to fix it. The Settings and History lists cannot be scrolled to the bottom there.
- The `tom-lookup-metta` replay cannot start on a local WebKit (suggestion dropdown), so its size checks were measured by script instead.
- Owner decisions on picks 1–6 (spec) are still open.

## Verdict
PASSED
- Review date: 2026-12-14
- Reviewer: independent Claude subagent, CodeRabbit, omp power-houses reviewer; fixes and verdict written by the implementer session (Sonnet 5.5)
- Independence: reduced for the fixes (same session as implementer); full for the first-pass findings
