<!-- exit 0; model group/freebees -->

**Blocker — Entry-pill enlargement leaks to GoldenDict if done in the shared stylesheet**
Evidence: `identity/css/dpd.css:252-264` (`a.dpd-button`, 2px 5px padding); `tools/css_manager.py:54-64` copies it into the webapp on every start, and `:72-81` compiles it into every GoldenDict export; `exporter/webapp/templates/home.html:24-25` loads `dpd.css` before `home.css`.
Failure: Editing `identity/css/dpd.css` ships taller pills in all GoldenDict dictionaries (offline copies users already downloaded cannot be recalled/reverted by a repo rollback). Editing the generated `exporter/webapp/static/dpd.css` is silently overwritten.
Fix: Override size only in `home.css` (later cascade). Rollback: delete the override; no data migration. If `dpd.css` is touched, rollback requires revert + `just css` + re-export.

**Major — Exact-form ranking in `make_dpd_html` changes every consumer, not just the webapp page**
Evidence: `exporter/webapp/toolkit.py:153-166` sorts by `pali_sort_key(lemma_1)` and renders both summary and full entry from that order; `tests/exporter/webapp/test_permalink.py:38-44` pins that the `/gd` GoldenDict route shares this resolution path; `toolkit.py:53-55` notes rendered HTML travels into GoldenDict, JSON bodies and third-party embeds.
Failure: Browser-extension/GoldenDict-route consumers see reordered results (e.g. `mettā` first for q=`mettā`); any snapshot/order assertion downstream flips. For q=`metta`, neither `metta 1` nor `metta 2` equals q, so the boost must be a stable tie-break only, or homonym order becomes DB-order-dependent.
Fix: Sort key `(lemma_1 != q, pali_sort_key(lemma_1))`, or gate behind a webapp-only flag. Rollback: revert the sort key — order is render-time, nothing stored. Permalinks are safe: bare-number lookups bypass the lookup table (`toolkit.py:141-143`, pinned by `test_permalink.py:14-18,34-44`), and anchors (`#{{lemma_1_}}`) are unchanged.

**Major — One-link-per-result touches 11 templates and removes the right-hand tap target**
Evidence: `exporter/webapp/templates/dpd_summary.html:1-7` and `see_summary.html:1-7` each render the word link and a `►` link to the same anchor; `kamma/threads/20261214_webapp_tester_fixes/egm/brief.md` §10 confirms 11 sibling `*_summary.html` files.
Failure: Partial edits leave inconsistent rows; removing `►` without enlarging `.summary-link` (`exporter/webapp/static/home.css:719-725`) makes the remaining target *smaller*, worsening finding #1.
Fix: Drop `►` in all 11, enlarge `.summary-link` padding in `home.css`. Tests: `test_see_webapp.py:54-65` asserts only headword + "see headword", so it survives; Playwright link-count expectations will flip (intended). Rollback: restore the `►` line per file. Anchors unchanged, so `#metta_1` permalinks survive.

**Major — Taller tabs/footer can squeeze the 100vh app shell and the Russian deployment inherits silently**
Evidence: `home.css:101-113` body is `height:100vh; overflow:hidden`; `.tab-link` at `home.css:132-147` has no padding/min-height; `.footer-pane a` at `home.css:810-813` has no padding; the 320px sideways-scroll compromise is deliberate at `home.css:479-485`. Language switching is a hostname swap (`home.html:118-131`), and no Russian template exists in this repo.
Failure: Raising tab/footer heights shrinks `.dpd-pane` (`home.css:731-743`) and can clip content at 320px; the change also applies to `ru.dpdict.net` sight-unseen if deployed from the same tree.
Fix: Cap heights (e.g. min-height via padding, not wrapping) and test 320px + ru host. Rollback: single `home.css` revert.

**Major — Touch tooltips cannot be CSS-only for the envelope link**
Evidence: `home.css:617-619` shows tooltips on `:hover` only; the envelope is an `<a target="_blank">` (`home.html:87-91`), so a first touch tap opens a new tab before any tooltip can appear — the duplicate-tab pile-up in REPORT.md #6 survives a pure-CSS fix.
Fix: Use `:focus-visible` tooltip display for the `?` `<button>` (`home.html:145`) with no JS; for the envelope, accept first-tap navigation or add a JS toggle that does not call `preventDefault` on keyboard activation. Rollback: revert the one rule/handler; no `localStorage` keys are involved (`home.html:34-60` keys — theme, fontSize, pane state — must remain untouched).

**Nit — Focus ring scoping and asset-cache versioning**
Evidence: `.search-box { outline:none }` with border-only focus at `home.css:275-293`; stylesheets are versioned via `?v={{ webapp_asset_version }}` at `home.html:24-28`.
Failure: A global `input:focus-visible` rule also hits settings checkboxes/radios; a `.search-box`-only rule leaves the Bold/Tipiṭaka/Query search boxes unfixed. If the asset version does not change with `home.css` content, returning users keep the cached stylesheet and the fix appears undeployed.
Fix: Scope the ring to all search inputs explicitly; confirm the version bumps on CSS change. Rollback: delete the rule.

No anchored change requires `localStorage` migration or permalink changes; every rollback above is a per-file git revert, except already-distributed GoldenDict exports.