# Plan — webapp fixes from the AI tester findings

Spec: `kamma/threads/20261214_webapp_tester_fixes/spec.md` (read it first;
fix ids F1–F9 and request lines R1–R10 refer to it).
No GitHub issue yet: ask the owner for the number before suggesting a commit
message (`#<issue> webapp: …`, all lowercase, max 72 chars).

## Architecture Decisions

- All webapp-only styling goes into `exporter/webapp/static/home.css`. The
  shared `identity/css/dpd.css`, `identity/css/dpd-variables.css` and the
  generated `exporter/webapp/static/dpd.css` are never edited, so GoldenDict
  exports keep their look. The one entry-button rule in `home.css` adds size
  only and carries a WHY comment.
- Search order is not touched (spec R11): `make_dpd_html` and
  `exporter/webapp/toolkit.py` stay as they are.
- The 12 summary templates get the same two attributes by hand. No macro
  refactor (out of scope).
- Tooltip behaviour stays pure CSS. No new JavaScript except the one
  `scrollIntoView` call in `dpd.js`.
- Proof comes from pytest (templates, welcome), a measurement
  script run against a LOCAL server (sizes, 320px layout, focus ring), the
  testers' 7 replay tests against the local server (annotation counts), and
  owner checks on a real phone and in GoldenDict. The live site is never
  the test target.
- Provisional picks (spec "Decisions made while the owner was away") are
  built as specified; the owner confirms or swaps them in Phase 0 or after
  the live test.

## Executor rules

Who: the implementing agent runs every task except those marked OWNER.
Allowed commands (and only these, beyond reading files):
- `uv run pytest …`, `uv run ruff check …`, `uv run ruff format …`,
  `uv run pyright …`, `just typecheck`, `graphify update .` and the prune line
  from `CLAUDE.md`.
- Start and stop the local webapp:
  `cd <repo root> && nohup uv run uvicorn exporter.webapp.main:app --host 127.0.0.1 --port 8080 > /tmp/wat-replay/server.log 2>&1 & echo $! > /tmp/wat-replay/server.pid`
  then wait with
  `timeout 300 bash -c 'until curl -sf http://127.0.0.1:8080/status > /dev/null; do sleep 3; done'`.
  Stop with `kill "$(cat /tmp/wat-replay/server.pid)"`, then confirm with
  `curl -sf http://127.0.0.1:8080/status || echo stopped`.
  Bind to 127.0.0.1 only (not `just webapp`, which binds 0.0.0.0).
- In `/tmp/wat-replay` only: `npm init -y`,
  `npm install -D @playwright/test@1.63.0`, `npx playwright test …`,
  `node measure.mjs …`, `python3 -I summarize_replay.py …`.
  Version 1.63.0 matches the browsers already in `~/.cache/ms-playwright`
  (chromium-1243, webkit-2359), so do NOT run `npx playwright install`.
- Every Playwright run sets `BASE_URL=http://127.0.0.1:8080` and
  `--workers=1`.
- `mkdir -p` and `cp` with targets inside `/tmp/wat-replay` or this
  thread's `artifacts/` folder; `grep` and `curl` to 127.0.0.1 for checks.
- Read-only git: `git status`, `git diff`, `git log`, `git check-ignore`.
Forbidden: any npm command in the repo root; any request to dpdict.net from
a script; submitting any form anywhere (R5); `git add/commit/stash/checkout/restore/reset`;
editing the three shared CSS files above.
Note: the webapp rewrites `exporter/webapp/static/dpd.css` from the identity
folder on every start. After each server start, run
`git status --porcelain exporter/webapp/static/dpd.css`. If it shows a change,
note it in this plan and leave the file alone; it is not this thread's change.

## Model Strategy

| Phase | Tier | Suggested model | Reason |
|---|---|---|---|
| 0 — Owner confirms picks | — | owner | decisions only |
| 1 — Baseline | Fast | Sonnet | commands and a small script |
| 3 — Result rows, welcome, gitignore | Fast | Sonnet | mechanical template edits |
| 4 — CSS and header links | Pro | Opus | layout across three widths and two themes, cascade and specificity judgement |
| 5 — Scroll into view | Fast | Sonnet | one call, one check |
| 6 — Final verification | Fast | Sonnet | runs and comparisons |

## Phase 0 — Owner confirms the provisional picks — *Owner*

- [~] OWNER: read spec section "Decisions made while the owner was away"
  and confirm or change picks 1–6. Changes go under a new request line in
  the spec with an `Answer`.
  → verify: the spec has an `Answer (user, <date>)` line for the
  confirmation, or the picks are changed in the spec before Phase 4 starts.
  If the owner said "build them and judge live" (R8), Phase 1 may start
  without this; Phase 6's owner checks then serve as the confirmation.

## Phase 1 — Baseline replay against the unchanged code — *Fast*

- [x] 1.1 Set up the scratch replay folder.
  `mkdir -p /tmp/wat-replay && cp -r <repo root>/web-agent-testers/tests <repo root>/web-agent-testers/traces /tmp/wat-replay/ && cd /tmp/wat-replay && npm init -y && npm install -D @playwright/test@1.63.0`
  → verify: `cd /tmp/wat-replay && npx playwright --version` prints
  `Version 1.63.0`; `git -C <repo root> status --porcelain` shows no new
  `package.json` or `node_modules` in the repo.
- [x] 1.2 Write `/tmp/wat-replay/summarize_replay.py`: reads a Playwright
  JSON report (path as argv[1]), walks it recursively, and for every test
  prints one line per annotation:
  `<spec file> | <test status> | <annotation type> | <annotation description>`,
  plus a line `<spec file> | <test status> | (none)` for a test without
  annotations. Sort the lines. Last line: counts of `known bug`,
  `bug fixed`, and failed tests. Uses only the standard library. Strip any
  absolute path down to the spec file name (no home paths in output).
  → verify: run it on the report from 1.3; the line count is at least 7.
- [x] 1.3 Start the local server (executor rules), then run the baseline:
  `cd /tmp/wat-replay && BASE_URL=http://127.0.0.1:8080 npx playwright test tests --workers=1 --reporter=json > before.json; python3 -I summarize_replay.py before.json > before.txt`.
  Copy `before.txt` to
  `<repo root>/kamma/threads/20261214_webapp_tester_fixes/artifacts/replay_before.txt`.
  → verify: `before.txt` lists all 7 spec files. Expected from REPORT.md:
  "known bug" annotations on the size checks in `nadia-search-and-read-entry`,
  `tom-lookup-metta`, `tom-find-contact-docs` and `arjun-search-metta`, and
  the ranking check in `arjun-search-metta-inflected` (that one stays a
  "known bug" after this thread: the order is not changed). Record the actual
  counts and any failed test in this plan under 1.3. A test that fails at
  baseline is environment, not this thread: note it, and exclude it from the
  Phase 6 comparison.
  NOTE 1.3 (baseline, 2026-12-14): 7 spec files ran. Counts: known bug=3 (nadia s8-targetSize-6 and -8, tom-find-contact-docs s10-targetSize-2), bug fixed=0. tom-lookup-metta timed out at s3 in 3 runs: in local WebKit the suggestion dropdown stays hidden after `fill`, so the test cannot start. Environment, not this thread: excluded from the Phase 6 comparison (sizes are measured by measure.mjs instead). arjun-search-metta-inflected timed out once, passed on rerun with known bug s4-targetSize-1. The ranking check in that test did not appear as a known bug at baseline, so there is nothing to compare for it.
- [x] 1.4 Write `/tmp/wat-replay/measure.mjs` (ESM, imports `chromium`,
  `webkit`, `devices` from `@playwright/test`). Arguments:
  `node measure.mjs <label>`; output folder
  `<repo root>/kamma/threads/20261214_webapp_tester_fixes/artifacts/measure/<label>/`.
  It runs three contexts against `http://127.0.0.1:8080`:
  (a) chromium 1280×800, (b) webkit with `devices["iPhone SE"]` but viewport
  320×568, (c) webkit `devices["iPhone SE"]` at its own 375×667.
  For each context, in light mode and in dark mode (set
  `localStorage.theme = "dark"` with `addInitScript`, then reload):
  1. Open `/`, wait for `#search-box`, screenshot `home-<ctx>-<theme>.png`.
  2. Open `/?q=metta`, wait for `.summary-link`, screenshot
     `results-<ctx>-<theme>.png`.
  3. Measure with `getBoundingClientRect()` and write `measure.json` with,
     per context and theme: the min and max height of `.tab-link`,
     `#search-help-button`, `#font-size-down`, `#font-size-up`,
     `.footer-pane a`, `#dpd-tab .button-box > a.dpd-button`; the min width
     of `#search-help-button`, `#font-size-down`, `#font-size-up`; for each
     `.tab-link`, whether its box lies fully inside `0..innerWidth`, and
     whether it overlaps any child box of `.header-controls`; and the
     summary anchor order (the `href` of each `.summary-link` that does not
     contain "►" text, in page order).
  4. Desktop only: open `/`, press Tab until the active element is the
     first `.tab-link` (max 30 presses, from the search box) and record
     `getComputedStyle(activeElement).outlineStyle` and `outlineWidth`;
     do the same for `#search-box` (focus it with `page.focus`, then press
     Shift+Tab and Tab to make the focus keyboard-driven). Screenshot each
     as `focus-<element>-<theme>.png`.
  The script never clicks a link that leaves 127.0.0.1 and never submits a form.
  `measure.json` layout (later tasks add the optional keys; `//` lines are
  notes, not part of the file):
  ```text
  {
    "<ctx>": {                      // "desktop", "phone320", "phone375"
      "<theme>": {                  // "light", "dark"
        "heights": {"<selector>": {"min": 0, "max": 0, "count": 0}},
        "widths":  {"<selector>": {"min": 0, "max": 0, "count": 0}},
        "tabs": [{"text": "", "insideViewport": true, "overlapsIcon": false}],
        "summaryOrder": ["#metta_1"],
        "focus": {"<selector>": {"outlineStyle": "", "outlineWidth": ""}},
        "tooltipVisible": {"<selector>": "visible"},
        "linkTargets": {"<selector>": "_blank"},
        "declensionVisible": true
      }
    }
  }
  ```
  `focus` exists for desktop only. A selector that matches nothing is
  stored with `"count": 0` and no min/max, never left out.
  → verify: `node measure.mjs before` exits 0 and writes `measure.json`,
  12 page screenshots (3 contexts × 2 themes × home and results) and 4 focus
  screenshots (2 elements × 2 themes). `measure.json` shows tabs about 18px
  high at baseline, matching REPORT.md.
- [x] 1.5 Phase check: stop the server. Confirm `artifacts/replay_before.txt`
  and `artifacts/measure/before/measure.json` exist and contain no
  `/home/` path (`grep -c /home/` → 0).
  → verify: both files exist; grep count 0.

## Phase 2 — removed

The ranking fix (F5) was dropped by the owner (spec R11): search results
keep Pāḷi alphabetical order, and `exporter/webapp/toolkit.py` is not
touched. Phase numbers stay as they are.

## Phase 3 — Result rows, welcome line, gitignore (F6, F8, F9) — *Fast*

- [x] 3.1 F6: in each of the 12 `exporter/webapp/templates/*_summary.html`
  files, add `aria-hidden="true" tabindex="-1"` to the anchor whose text is
  `►` (keep its class and href). `root_summary.html` uses class
  `root-summary-link`; keep it.
  Add `tests/exporter/webapp/test_summary_templates.py`: for every file
  matching `exporter/webapp/templates/*_summary.html`, read the text, find
  every `<a …>►</a>` with a regex, assert there is exactly one, and assert
  it contains `aria-hidden="true"` and `tabindex="-1"`; also assert the
  glob finds 12 files.
  → verify: `uv run pytest tests/exporter/webapp/test_summary_templates.py`
  passes; with one template's attributes removed it fails (revert proof,
  restore at once).
- [x] 3.2 F8: in `exporter/webapp/templates/welcome.html`, insert
  `<p class="message">{{ site.description }}</p>` as the first line.
  Extend `tests/exporter/webapp/test_startup_template.py`: in the existing
  parametrized test, also assert
  `(f'<p class="message">{SITE_FACTS["description"]}</p>' in output) == welcome`.
  Assert on the whole paragraph, not the bare description: `home.html:9-13`
  already puts the description into the `<meta name="description">` and
  `og:description` tags of every render. The description has no characters
  that autoescape changes.
  → verify: `uv run pytest tests/exporter/webapp/test_startup_template.py`
  passes; removing the new line from `welcome.html` makes the `welcome=True`
  case fail (revert proof, restore at once).
- [x] 3.3 F9: append to `.gitignore`, under a comment
  `# web-agent-testers: screenshots, logs, browser state`:
  `/web-agent-testers/runs/`, `/web-agent-testers/run/`,
  `/web-agent-testers/report/`.
  → verify: `git check-ignore -q web-agent-testers/runs && echo ignored`
  prints `ignored`; `git status --porcelain web-agent-testers` still lists
  the folder as untracked (tests, traces, md files remain visible).
- [x] 3.4 Phase check: `uv run pytest tests/exporter/webapp/` all green;
  `uv run ruff check` and `uv run ruff format --check` and
  `uv run pyright --project /dev/null` on the two test files.
  → verify: zero failures, zero lint or type errors.
  NOTE 3.4: `uv run pytest tests/exporter/webapp/` = 231 passed, 1 failed: `test_db_query.py::test_the_most_filters_allowed_run_within_the_budget` (a time budget; another webapp was running on the machine). It reads no file this thread changed. Not touched.

## Phase 4 — CSS and header links (F1, F2, F3, F4) — *Pro*

All edits in `exporter/webapp/static/home.css` and
`exporter/webapp/templates/home.html`. Place new top-level rules next to the
rule they extend (tabs near `.tab-link`, buttons near `.small-button`,
tooltips near `.tooltip`, footer near `.footer-pane a`). Edit the existing
`@media (max-width: 576px)` block at `home.css:478` for phone rules. Do not
add or move any `@media (max-width: 750px)` block (test_deep_link_pending.py
checks its position).

- [x] 4.1 F1 + F4 together (they interact at 320px):
  - `.tab-link`: add `box-sizing: border-box; min-height: 28px; padding: 4px 6px;`
    (border-box: 28px is the whole tab including border, about 10px more than today).
  - `.small-button`: add `min-width: 24px; min-height: 24px;`.
  - In the 576px block, `#search-form .small-button`: add
    `min-width: 24px; min-height: 24px;`.
  - `.footer-pane a`: add `display: inline-block; box-sizing: border-box; min-height: 24px; padding: 2px 0; line-height: 20px;`.
  - New rule after `.summary-link`:
    `/* Webapp only: entries in GoldenDict keep the compact buttons from identity/css/dpd.css. */`
    `#dpd-tab .button-box > a.dpd-button { min-height: 24px; box-sizing: border-box; display: inline-flex; align-items: center; }`
  - In the 576px block, replace the `.tab-buttons { min-width: 0; overflow-x: auto; scrollbar-width: none; }`
    rule and its comment with: a comment saying why (all four tabs must be
    visible on a phone; the icons take their own row), then
    `.top-controls { flex-wrap: wrap; }`,
    `.header-controls { order: -1; width: 100%; justify-content: flex-end; }`,
    `.tab-buttons { width: 100%; flex-wrap: wrap; gap: 2px; }`,
    `.tab-link { border-width: 1px; border-radius: 7px; }`.
  Restart the server, run `node measure.mjs phase4-sizes`.
  → verify: in `artifacts/measure/phase4-sizes/measure.json`, every context and
  theme has min height ≥ 28 for `.tab-link`, ≥ 24 for the other five
  selectors, min width ≥ 24 for the three small buttons; at 320 and 375
  every `.tab-link` is inside the viewport and overlaps no header icon. Look
  at `results-*-320*.png`: icons on the top row, tabs on one or two rows
  below, no clipped tab. Desktop screenshot: tabs on one row, entry buttons
  only slightly taller than in `measure/before`.
- [x] 4.2 F2: add after the light-mode `.search-box:focus` rule
  (`home.css:291-293`, not the `.dark-mode` one):
  `button:focus-visible, a:focus-visible, input:focus-visible, select:focus-visible, .search-box:focus-visible, .tab-link:focus-visible { outline: 2px solid var(--primary-alt); outline-offset: 2px; }`
  with a comment naming the measured contrast (4.24:1 light, 4.10:1 dark).
  Existing `outline: none` declarations stay: `:focus-visible` is more
  specific than the bare class rules and wins only on keyboard focus.
  Restart, `node measure.mjs phase4-focus`.
  → verify: `artifacts/measure/phase4-focus/measure.json` desktop focus entries show `outlineStyle: "solid"`
  and `outlineWidth: "2px"` for both `.tab-link` and `#search-box`, light and
  dark; `focus-*.png` show a visible ring.
- [x] 4.3 F3: in `home.css` replace `.help:hover .tooltip { visibility: visible; }`
  with three rules and a WHY comment (iOS treats a tap on a link whose hover
  reveals content as hover only, and Safari does not focus buttons on tap):
  `button.help:hover .tooltip, span.help:hover .tooltip { visibility: visible; }`,
  `@media (hover: hover) { a.help:hover .tooltip { visibility: visible; } }`,
  `.help:focus-visible .tooltip { visibility: visible; }`.
  Add `@media (hover: none) { [data-title]:hover::after { content: none; } }`
  next to the `.clear-history-button[data-title]:hover::after` rule.
  In `home.html`: the envelope `<a>` (href `https://forms.gle/…`) gets
  `target="dpd_email_updates"` and `aria-label="Email updates"`; the RSS `<a>`
  gets `target="dpd_rss"`. Nothing else in `home.html` changes.
  Restart, extend `measure.mjs` as below, run `node measure.mjs phase4-tooltips`.
  → verify: `uv run pytest tests/exporter/webapp/` green (template tests read
  `home.html`). In chromium desktop (hover: hover), hovering the envelope
  shows "Email updates" and hovering "?" shows the Velthuis list: add both
  checks to `measure.mjs` as `tooltipVisible` entries (hover, then read
  `getComputedStyle(tooltip).visibility`), and record `visible` for both.
  WebKit iPhone context: tap "?" with `page.tap` and record its tooltip
  visibility (expect `visible`, as today). Do NOT tap the envelope or RSS
  (they leave 127.0.0.1); instead record their `target` attributes from the
  DOM (`dpd_email_updates`, `dpd_rss`).
- [x] 4.4 Phase check: `uv run pytest tests/exporter/webapp/` green; run
  `node measure.mjs phase4-final` on the final CSS.
  → verify: all Phase 4 numbers above hold together in the final run;
  `git diff --stat` touches only `home.css` and `home.html` in this phase.
  NOTE 4.x: measured in `artifacts/measure/phase4-final`: tabs 28px, other five selectors 24px, small buttons 24px wide, all four tabs on screen with no icon overlap at 320 and 375, focus ring solid 2px on tab and search box in both themes, envelope and Velthuis tooltips visible on desktop hover, Velthuis visible after a tap on iPhone, link targets `dpd_email_updates` and `dpd_rss`. The measure script waits 500 ms before reading the ring, because the 0.3 s transition on tabs gave a 3px reading mid-fade.
  NOTE 4.3: the `[data-title]` rule is inside `@media (hover: none)` as specified; it is not exercised by the measure script (no tap on footer links).

## Phase 5 — Scroll an opened section into view (F7) — *Fast*

- [x] 5.1 In `exporter/webapp/static/dpd.js`, inside the delegated click
  handler, after the `if (oneButtonToggleEnabled) {…} else {…}` toggle and
  before the `close` / `active` handling, add:
  `if (!target.classList.contains("hidden")) { target.scrollIntoView({ block: "nearest" }); }`
  with a WHY comment (an opened section can start below the pane's visible
  area; panels are filled synchronously by `openPanels`).
  Extend `measure.mjs` with a desktop-only step: open `/?q=metta`, click
  the `declension` button of the first entry (`#dpd-tab .button-box > a.dpd-button`
  with text `declension`), wait 300 ms, and record whether the opened
  `#declension_<lemma_1_>` element (`dpd_headword.html:1280`; take the id
  from the button's `data-target`) has its top inside `#dpd-pane`'s visible box.
  If the first entry has no declension button, use the first entry that has one.
  → verify: `node measure.mjs phase5` records `declensionVisible: true`;
  `uv run pytest tests/exporter/webapp/` green.
  NOTE 5.1: the first desktop entry's declension is already visible at baseline, so `declensionVisible: true` alone proves little. A probe on the last of 17 declension buttons for `dhamma` showed the opened section top aligned with the pane top (115 vs 113), as the "nearest" rule predicts for a section taller than the pane.

## Phase 6 — Final verification — *Fast*

- [x] 6.1 Full checks: `uv run pytest tests/exporter/webapp/`,
  `uv run pytest tests/` (note pre-existing failures without fixing them),
  `just typecheck`, and the per-file lint/type commands for every touched
  Python file.
  → verify: webapp suite green; `just typecheck` 0 errors. For any failure
  outside `tests/exporter/webapp/`, check whether it touches a file this
  thread changed. If not, note it here as pre-existing and leave it.
- [x] 6.2 After-replay: restart the server, then
  `cd /tmp/wat-replay && BASE_URL=http://127.0.0.1:8080 npx playwright test tests --workers=1 --reporter=json > after.json; python3 -I summarize_replay.py after.json > after.txt`.
  Copy to `artifacts/replay_after.txt`. Compare with `replay_before.txt`.
  → verify: every size-check `known bug` from the baseline now reads
  `bug fixed`; the ranking check in `arjun-search-metta-inflected` still
  reads `known bug` (order unchanged by design). No test passed at baseline
  and fails now, except a failure in
  the envelope step of `tom-find-contact-docs` (expected: F3 changes the
  two-tap). Write the comparison (one line per changed annotation) into
  `artifacts/replay_compare.md`.
- [x] 6.3 Write `artifacts/owner_checks.md`: the exact commands to start
  the local server (`cd <repo root> && just webapp`), and the checks the
  agent cannot do:
  (1) on a real iPhone or Android phone on the same network, at
  `http://<laptop-ip>:8080`: the envelope opens the Email updates form on the
  first tap and a second tap reuses that tab (do NOT submit the form); "?"
  still shows the Velthuis help; all four tabs are visible.
  (2) GoldenDict: add `http://127.0.0.1:8080/gd?search=%GDWORD%` as a
  website source; look up "mettā"; open "declension" on a
  long entry: it scrolls into view; the entry buttons look as before.
  (3) desktop: Tab through the page, the ring is visible in light and dark.
  Each check lists the pick from the spec it confirms.
  → verify: the file exists and names every provisional pick (1–6).
- [x] 6.4 Clean up: stop the server; `graphify update .` then the prune line
  from `CLAUDE.md`; confirm
  `git status --porcelain` shows only this thread's files (the 12 templates,
  `welcome.html`, `home.html`, `home.css`, `dpd.js`, the two
  test files, `.gitignore`, this thread's folder) plus files that were
  already dirty before Phase 1 (`resources/other-dictionaries`,
  `web-agent-testers/`). Leave `/tmp/wat-replay` in place for the owner.
  → verify: the status list matches; no `package.json` or `node_modules`
  in the repo root; `grep -rc /home/ kamma/threads/20261214_webapp_tester_fixes/artifacts`
  shows 0 for every file.
- [x] 6.5 Report and stop: tell the owner to run `/kamma:3-review`; suggest
  the commit message only once the issue number is known. No commits.
  → verify: the plan's tasks are all ticked or carry a note.

  NOTE 6.1: `uv run pytest tests/` = 3421 passed, 2 failed: `test_db_query.py::test_the_most_filters_allowed_run_within_the_budget` and `test_tipitaka_db_deadline.py::test_four_ordinary_searches_at_once_do_not_time_each_other_out`. Both are timing tests under machine load (load average 3.4, other webapps running). Neither reads a file this thread changed. Both still failed with my server stopped. Not touched. `just typecheck`: 0 errors.
  NOTE 6.2: see `artifacts/replay_compare.md`. The 2 size "known bug" lines that run locally are now "bug fixed".
  NOTE Phase 0: still open for the owner (picks 1-6); work was built provisionally per R8/R10.

## Added after the owner's test (R13)

- [x] 7.1 F10: both Velthuis help boxes in `home.html` became a 3-column table; `.velthuis-table` rules added to `home.css`.
  → verify: screenshot of the hovered "?" in chromium light shows three aligned columns (done); `uv run pytest tests/exporter/webapp/` green.
- [x] 7.2 F11: Bold Definitions help box opens upward from the left on phones (576px block). The sideways-phone attempt (`100dvh`, settings pane scroll) was reverted at the owner's request.
  → verify: screenshots at 448px and 1280px show the whole table on screen (done).
- [x] 7.3 F12: review fixes (welcome line in `app.js`, `label.help` tooltip rules, `rel="noopener"`, switch focus ring, help-box rule moved to the 750px block).
  → verify: browser probes on a fresh server: welcome line present after load; label tooltip visible on hover and on keyboard focus; box fully on screen at 448, 700 and 1280px; `uv run pytest tests/exporter/webapp/` = 232 passed, 1 failed (the known load-timing test); `just typecheck` 0 errors.
- [x] 7.4 Clean up: the `web-agent-testers/` folder moved into `artifacts/web-agent-testers/` (reports, tests, traces); runs, run and report folders and all 64 measure screenshots deleted.
  → verify: `web-agent-testers/` no longer exists; no `.png` in the thread; no home path in the thread files.
