<!-- exit 0; model group/freebees -->

## Observability findings

**Major — Replay tests pass before and after fixes; annotations are the only signal.**
Evidence: `web-agent-testers/tests/nadia-search-and-read-entry.spec.ts:19-27`, `tom-lookup-metta.spec.ts:46-52`. `knownBug()` catches the failed size check, records “known bug”, and returns — Playwright exits 0 either way. Scenario: owner runs replay post-deploy, sees green, cannot tell whether targets grew. Fix: run with a JSON/HTML reporter and gate on annotation text (`bug fixed` present, `known bug` absent); never gate on exit code alone. Snapshot that annotation list pre-deploy as baseline.

**Major — Most hypothesized fixes have no replay assertion at all.**
Evidence: `arjun-search-metta.spec.ts:20-31` (clicks “metta 1”, asserts nothing); `arjun-search-metta-inflected.spec.ts:38-44` (clicks link named “mettā”, regardless of order); `nadia-inflected-form-lookup.spec.ts:13-26` (same). Scenario: exact-form-first ranking (`exporter/webapp/toolkit.py:143-166`, sorts only by `pali_sort_key(lemma_1)`), focus ring (`home.css:275-293`, no `:focus-visible`), touch tooltips (`home.css:617` hover-only), 320px tab strip (`home.css:479-485`), and one-link-per-result can all remain broken while all 7 tests pass. Fix: add a server-side unit test asserting summary order for `q=mettā` vs `q=metta` (homonyms 1/2 preserved) — the replay tests here prove reachability, not rank. Add explicit checks: focused search-box contrast, tab bounding boxes within viewport at 320px, link count per summary row.

**Major — Two specs encode the bug or break when it is fixed.**
Evidence: `tom-find-contact-docs.spec.ts:42-53` expects the envelope’s first tap to merely reveal “📧 Email updates” and second tap to open it (`home.html:87-91`, `target=_blank`); `tom-open-feedback.spec.ts:23` uses `getByRole("link",{name:"feedback"}).nth(1)`. Scenario: fixing first-tap/duplicate-link behaviour makes these fail for the *right* reason, indistinguishable from a regression. Fix: rewrite those steps beforeusing them as a gate; drop brittle `.nth()`/tab-index selectors (`tom-find-contact-docs.spec.ts:28-34`).

**Major — All specs default to production.**
Evidence: every spec, e.g. `arjun-search-metta.spec.ts:10-14`: `baseURL: process.env.BASE_URL ?? "https://dpdict.net"`, no Playwright config. Scenario: forgetting `BASE_URL=127.0.0.1:8080` (“just webapp”) verifies nothing locally and loads prod. Fix: require explicit `BASE_URL` in the runbook; run local first, live second.

**Major — Server metrics cannot attribute a fix or a regression.**
Evidence: `exporter/webapp/main.py:528-537,600-680` — in-memory counters only (reset on restart), last-10 URL history, avg/max timing by route-pattern; no status codes, no percentiles, no per-query data, exclusion of `/static`. Scenario: after deploy, `/status` cannot say “search now slower”, “`mettā` now first”, or “new CSS served”. Fix, cheap: (1) confirm the deployed HTML’s `?v={{webapp_asset_version}}` (`home.html:19-23`; static URLs cached a year) changed and the fetched CSS contains the new rule — otherwise browsers serve stale CSS and the fix looks failed; (2) snapshot `/status` + Prometheus `/metrics` terms before/after; (3) a unit test, not metrics, for ranking. Note the ranking change is in shared `make_dpd_html`, also used by `/gd` (`main.py:270-295`), and pill styling lives in shared `identity/css/dpd.css:252` — replay tests cover neither GoldenDict nor the other tabs/lookup branches (`toolkit.py:166-280` roots/abbrev/grammar/epd/variant).

**Nit — The one-off 30s timeout warrants no code work.**
Evidence: `web-agent-testers/REPORT.md` item 12 — once, immediate retry fine; home route is outside `LOOKUP_PATHS` queue (`main.py:550-597`). Scenario: n=1 navigation timeout (includes third-party Google Fonts, `home.html:17`) is not evidence of a server fault. Fix: only check proxy/uvicorn logs and `/status` max-time for `/` around that timestamp *before the next restart erases them*; spend effort only if it recurs.

**Nit — Coverage is one word on one tab.**
All 7 specs search only “metta/mettā” on the DPD tab. Regressions in CST Bold, Tipiṭaka Translations, Database Query, or dark mode are invisible. Fix: rely on existing `tests/exporter/webapp/` (29 files) for the Python change, and treat replay as a smoke test, not a regression suite.