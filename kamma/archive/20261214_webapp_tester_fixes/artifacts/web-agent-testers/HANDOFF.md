# Handoff: dpdict.net tester findings -> fix plan

For: Claude Code session in the dpd-db repo.
First instruction: read this file and `web-agent-testers/REPORT.md`, inspect the
relevant webapp code, then draft a fix plan (files to change, order, risks,
verification). Wait for the owner's go-ahead before editing code.

## What happened

On 2026-12-14 the web-agent-testers tool (AI personas driving real browsers)
tested the live site https://dpdict.net. Three personas ran in parallel on free
models: nadia (Desktop Chrome), tom (iPhone SE, 320px), arjun (Galaxy S24,
increased contrast). Main path tested: search "metta" / inflected "mettā",
open and read entries. No tester submitted the feedback form.

## Artifacts (all under web-agent-testers/ in the repo root, untracked)

- `REPORT.md` — merged findings, most serious first, with screenshot paths.
- `report/index.html` — visual report (open in a browser; per-persona pages too).
- `runs/<persona>/report.md` — per-persona reports (nadia, tom, arjun).
- `runs/<persona>/log.jsonl` + `run.json` — every wat command, checks, timings.
- `traces/*.trace.json` (7) and `tests/*.spec.ts` (7) — replayable Playwright
  tests, one per path the testers took. Paths: nadia-search-and-read-entry,
  nadia-inflected-form-lookup, tom-lookup-metta, tom-find-contact-docs,
  tom-open-feedback, arjun-search-metta, arjun-search-metta-inflected.
  Size bugs recorded in the traces show as "known bug" annotations on replay
  and flip to "bug fixed" once fixed.

Tooling state: wat's Playwright 1.63.0 is installed at `~/.web-agent-testers`
with browsers chromium-1243 / webkit-2359 / firefox-1543 in
`~/.cache/ms-playwright` (all three engines verified starting). The omp skill
copy lives at `~/.agents/skills/web-agent-testers/` (wat command:
`node ~/.agents/skills/web-agent-testers/scripts/wat.ts`).
In Claude Code the same tool installs as a plugin:
`/plugin marketplace add pierridotite/web-agent-testers` then
`/plugin install web-agent-testers@web-agent-testers`; it reuses the installs
above, nothing new downloads.

## Safety constraints (non-negotiable)

- dpdict.net is the LIVE production site. The feedback form writes to the
  owner's real Google Sheet. NEVER submit it (or any form that messages real
  people); opening the page to inspect layout is fine.
- No real personal data, no account creation. Made-up data only.
- Testing against production adds real search load; prefer a locally served
  copy of the webapp for fix verification if the repo supports it — find how
  in the repo docs/justfile, do not guess a serve command.

## Findings, condensed (full detail + screenshots in REPORT.md)

1. Tap targets under 24px everywhere (all 3 personas, measured): top tabs
   18px high; entry pill links (grammar/examples/declension/feedback/...)
   21px; "?" button 20.8px; font-size buttons 21px; footer links 20px.
   31 sub-24px targets on one results screen (nadia).
2. No clear "what is this / contact / feedback" route on the home page (tom):
   envelope icon actually opens an off-site Google "Email updates" form in a
   new tab; the only on-site feedback is a small pill on an entry after a
   search; docs header truncates to "Digit..." on mobile with contact behind
   a hamburger menu.
3. Tab strip clipped at 320px (tom; arjun saw the sideways-scrolling box on
   every page): "Tipiṭaka Translations" cut in half, envelope icon drawn over
   it, "Database Query" entirely off-screen (123px overflow).
4. Ambiguous duplicate search results (nadia, arjun): each row links twice to
   the same anchor (word + "►"); "metta 1 / metta 2 / mettā / metta grammar"
   look alike; searching inflected "mettā" still ranks metta 1/2 first.
5. Entry reads inside an inner scrolling pane (nadia): the page itself barely
   scrolls, declension/examples sit below the pane fold cut off mid-row with
   no obvious scrollbar; grammar table cramped at 320px (tom).
6. Icon-only buttons with no visible labels (nadia, tom): History, Settings,
   envelope, RSS, language. Envelope also needs two taps (first only shows a
   tooltip) and repeated taps pile up duplicate tabs.
7. Settings labels don't state current on/off state (nadia): "grammar closed /
   open", "summary hide / show" rely on switch position alone.
8. Cryptic home page (nadia, arjun, tom): no plain "what DPD is / it's free"
   sentence; licence only in small print; unexplained CST/Velthuis/niggahīta
   jargon; search placeholder is a full sentence; the "?" tooltip covers the
   home instructions; footer version reads like a build timestamp.
9. Examples are Pāḷi only, no English translation visible (nadia).
10. Weak search-box focus ring, measured 1.6:1 (arjun).
11. Tapping a search suggestion gives only a spinner, suggestions look like
    plain text (tom).
12. One transient 30s home-page load timeout (nadia, once) — check server
    logs; not necessarily a code fix.

Not a bug: the "dpd logo" link flagged as nameless actually has the accessible
name "dpd logo" (recorded as a passing check). Entry text contrast measured
17.35:1. Search, suggestions, homonym list, grammar/examples/declension all
worked.

## Suggested fixes (owner's order of preference, adapt in the plan)

Phase 1 — quick, low risk:
1. Raise targets: tabs >=32px high; entry pills, "?", font buttons >=28-32px;
   footer links get padding. Acceptance: replay size bugs flip to fixed.
2. Clear `:focus-visible` ring on the search box (>=2:1 change).
3. Shorten placeholder to "Search Pāḷi or English..."; move Velthuis help to
   visible text under the box instead of a covering tooltip.
4. Visible text labels (or hover+focus tooltips) on icon buttons; envelope
   works on first tap, no duplicate tabs.

Phase 2 — home/results:
5. Plain intro sentence near search (what DPD is, free/open, non-commercial
   licence in plain words) + a visible Feedback/Contact link on home;
   envelope visibly labelled "Email updates".
6. Fix the 320px tab strip: shrink/wrap tabs or make side-scroll obvious;
   move envelope out of the strip so it cannot overlap.
7. One link per search result; rank the exact searched form first ("mettā"
   search -> mettā entry first); visually distinguish "metta grammar".
8. Stateful settings labels ("Grammar: open") matching switch state.
9. Suggestions as obvious buttons with active/loading state.

Phase 3 — structure/content:
10. Let the page scroll instead of an inner pane (preferred), or visible
    scrollbar + scroll expanded sections into view; roomier grammar table
    on narrow screens.
11. Translation beside examples, or "Translations live in the Tipiṭaka
    Translations tab" at the examples heading.
12. Gloss/retire home-page jargon; human footer version label; un-truncate
    the docs header on mobile.

## Where to look in the code (find, don't guess)

The webapp whose pages the testers drove is served from this repo (start from
`exporter/webapp/` and the UI templates/styles there). Useful search strings
in the code: the four tab labels ("Database Query", "Tipiṭaka Translations",
"CST Bold Definitions"), the pill labels (grammar, declension, "root family",
"compound family", frequency, feedback), the "?" help button, the settings
column labels ("grammar closed / open"), the search ranking code (why
"mettā" ranks below "metta 1/2"), and the suggestion dropdown. Confirm each
before proposing a change to it.

## Verification plan (owner will test)

1. Baseline replay BEFORE fixes, in a scratch folder (do NOT
   `npm install -D` in the dpd-db root — it is a Python repo and that would
   create package.json churn):

   mkdir /tmp/wat-replay && cp -r web-agent-testers/tests web-agent-testers/traces /tmp/wat-replay/
   cd /tmp/wat-replay && npm install -D @playwright/test && npx playwright install
   BASE_URL=<local-or-live-url> npx playwright test tests

   Expect: tests pass, size bugs annotated as known bugs.
2. After fixes: re-run the same replay — target-size annotations should read
   "bug fixed"; no test should newly fail.
3. Visual spot-checks at 320px width (tab strip readable, no overlap) and
   desktop (pills/tabs taller, focus ring visible with Tab key).
4. Search "mettā": exact-form entry ranks first, one link per result.
5. Optional full re-test: `/web-agent-testers:test-site <url>` in Claude Code
   (or the wat command above via the omp skill), same personas, same
   no-feedback-submission rule.
6. Repo gates per AGENTS.md: touched Python files get ruff + pyright; commit
   only when the owner asks.

## Open questions for the plan

- Is the inner scrolling pane intentional (fixed layout) or legacy? That
  decides fix 10's scope.
- Where does search ranking sort exact vs related forms, and can exact-form
  be boosted without breaking homonym order (metta 1/2)?
- Do the settings switches have an accessible name/state already, or only
  visible position? Affects fix 8's implementation.
- Suggest a `.gitignore` addition for `web-agent-testers/runs/`, `run/` and
  `report/` (screenshots/logs/browser state) while keeping `traces/` and
  `tests/` committable.
