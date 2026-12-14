<!-- exit 0; model group/freebees -->

**Load lens (first):** All six anchored fixes are client-side (CSS) or in-process (Python sort/template). No new routes, no new DB queries — the ranking fix reorders headwords already fetched (toolkit.py:152-155); removing the duplicate "►" link shrinks the HTML. Cache-busting: stylesheets already carry `?v={{ webapp_asset_version }}` (home.html:33-37); a home.css edit reaches users only if that version is bumped. The 7-test replay against the live site adds read-only search/load queries per test (each searches "metta"/"mettā", switches tabs, may open off-site docs/envelope links) — nonzero but small; cheapest verification is a local serve (`just webapp`, uvicorn:8080 per repo docs) and the replay with `BASE_URL=http://localhost:8080` in a scratch dir. Never submit the feedback form.

Findings:

1. **Tap targets <24px (Major).** Evidence: `home.css:131-143` (.tab-link: font-size .8em, no padding/min-height), `home.css:570` (.small-button height 1.3em), `identity/css/dpd.css:252` (a.dpd-button padding 2px 5px), `home.css:810` (.footer-pane a, no padding). Scenario: 18px tabs, 21px pills/"?" buttons, 20px footer links; mis-taps. Fix: webapp-only overrides in home.css (min-height 32px for .tab-link, ≥28px for .small-button/.footer-pane a). Do not touch identity/css/dpd.css (shared with GoldenDict).

2. **No visible focus ring on search box (Major).** Evidence: `home.css:275-293` (.search-box `outline: none`; :focus only recolors the border). Scenario: measured 1.6:1. Fix: home.css `:focus-visible` ring ≥2:1.

3. **Tooltips hover-only; envelope double-taps (Major).** Evidence: `home.css:617` (`.help:hover .tooltip`), `home.html:87-91` (envelope is `<a target="_blank">`). Scenario: on touch, first tap only hovers; repeated taps open duplicate tabs. Fix: show tooltips on focus/touch too, and make the envelope open one tab.

4. **Tab strip clipped at 320px (Major).** Evidence: `.tab-link` has no padding/min-height (home.css:131-143); at ≤576 the strip is `overflow-x: auto; scrollbar-width: none` (home.css:474-481). Scenario: "Tipiṭaka Translations" cut, "Database Query" off-screen. Fix: webapp-only CSS min-heights (also fixes #1) plus wrap or a visible scroll affordance at 320px; keep the envelope out of the strip if it overlaps.

5. **Exact-form-first ranking missing (Major).** Evidence: `toolkit.py:152-155` sorts headwords only by `pali_sort_key`, so "metta 1/2" precede "mettā" even when q=mettā. Scenario: first tap on a result opens the wrong entry. Fix: sort key `(lemma_1 != q, pali_sort_key(lemma_1))` — in-memory, no extra queries.

6. **Two links per result (Major).** Evidence: `dpd_summary.html:2` and `:7` (word link + "►" link to the same anchor). Scenario: duplicated targets confuse AT. Fix: remove the "►" link in the summary row templates.

Rejected (code contradicts): long placeholder — the search input has no placeholder (home.html); the sentence is welcome.html:1 content, keep. Example English translations — db stores Pāḷi + citation only. Desktop inner pane — body `height:100vh; overflow:hidden` (home.css:101-113) is the intentional desktop shell; below 750px the body scrolls the whole page. Leave content wording (intro sentence, settings labels) to the owner. The one slow home load was transient (check server logs; not a code fix).