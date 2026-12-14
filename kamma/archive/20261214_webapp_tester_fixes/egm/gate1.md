# Gate 1 — idea stress test

Backend: omp CLI, `magpie/group/freebees`, read tool only, no context files,
no session (`omp -p --mode json --no-tools --tools read --no-context-files`).
Smoke probe passed (read `kamma/workflow.md`, returned its first line, 2 s).
Owner asked for many reviewers, so each of the six lenses ran twice
(sets `g1_*` and `g1b_*`, 12 Goldfish, all in parallel). A watchdog stopped any
run whose event log stopped growing for 300 s (`raw/watchdog.log`).
The free group routes each call to a free model of its choice (seen in the
gateway log: muse-ember-1.1-free, flint-latest:free, deepseek-v4.1-flash-free,
big-pickle, gpt-6-luna, gemini-4-hydrogen); the per-review model is not logged.

Raw findings: `raw/g1_<lens>.md`, `raw/g1b_<lens>.md` (lenses: contrarian,
cost, ux, compat, sre, debt). Line numbers in the reviews are often a few lines
off; every finding below was checked against the source before its decision.

## Disposition

| # | Finding (deduplicated) | Sev | Raised by | Decision | How checked | Where fixed |
|---|---|---|---|---|---|---|
| 1 | "Long placeholder" fix is phantom: the search box has no placeholder; the sentence is `welcome.html:1` | Major | contrarian ×2, cost, ux | Accept | read `home.html:127-129`, `welcome.html:1` | spec: not included |
| 2 | Desktop inner scrolling pane is the design (100vh app shell); phones already scroll the page | Major | contrarian ×2, cost | Accept | `home.css:101-113`, `:1111-1114` | spec: not included; only scroll an opened section into view |
| 3 | Pill size change must not go into `identity/css/dpd.css`: copied to GoldenDict exports | Blocker | compat-b, cost-b, ux, contrarian | Accept | `tools/css_manager.py:53-80` | spec F1: webapp-only rule in home.css |
| 4 | A home.css pill override duplicates the shared rule and can drift | Major | debt ×2 | Accept in part | rule only adds `min-height`/padding-block, never redeclares colours/hover | spec F1: one scoped delta rule with a WHY comment |
| 5 | 32–44px targets overshoot; WCAG 2.2 AA (2.5.8) is 24px; bigger pills cost entry density | Major | ux-b, contrarian ×2 | Accept | handoff asked 28–32 | spec F1: 24px minimum, tabs 28px (owner judges live) |
| 6 | The ≤576px rule forces `#search-form .small-button` back to 1.3em, undoing a global size fix | Major | debt | Accept | `home.css:511-515` | spec F1 edits that rule too |
| 7 | Taller tabs widen the already-overflowing 320px strip; fix the two together | Major | ux-b, debt-b, compat-b | Accept | `home.css:479-485` | spec F4 (wrap) |
| 8 | Focus ring only on search box leaves tabs etc. with `outline:none` | Major | ux-b, debt-b, debt | Accept | `.tab-link` `outline:none` at `home.css:139` | spec F2: one shared `:focus-visible` rule |
| 9 | Envelope is an `<a target=_blank>`: CSS focus tooltips cannot make it one-tap; repeat taps open new tabs | Major | compat-b, ux-b, contrarian-b | Accept, different fix | first-tap delay comes from iOS hover emulation of the hover-revealed tooltip | spec F3: hover tooltips only under `@media (hover: hover)`; envelope `target` named so repeat taps reuse one tab |
| 10 | "?" is a `<button>`: show its tooltip on focus too | Major | ux-b, compat-b | Accept | `home.html:134-160` | spec F3 |
| 11 | Ranking: use stable key `(exact != q, pali_sort_key(lemma_1))`; no new queries | Major | all | Accept | `toolkit.py:152-155` | spec F5 (exact = `lemma_clean == q`) |
| 12 | Homonym order "undefined DB order" | Major | debt, debt-b, compat-b | Reject | `lemma_1` is unique ("metta 1" vs "metta 2"), so `pali_sort_key(lemma_1)` already orders homonyms totally | — |
| 13 | Exact match in a later lookup row loses | Major | contrarian, ux-b, debt-b | Reject | the only other row is key `q + "."`; live db: 0 `%.` keys carry headwords | — |
| 14 | Ranking function also serves `/gd` (GoldenDict online lookup) and `/search_html` | Major | cost-b, compat-b, sre-b | Accept | `main.py:224,255,284` | spec F5: intended, owner checks GoldenDict |
| 15 | One link per row: 11 templates; removing "►" shrinks the tap target | Major | debt ×2, compat-b | Accept | `grep ► templates` = 11 files | spec F6: keep "►" visible and tappable, hide it from screen readers and Tab (`aria-hidden`, `tabindex=-1`) |
| 16 | Replay tests exit 0 whether size bugs are fixed or not; only annotations show it | Major | sre ×2 | Accept | `knownBug()` in every spec | plan: JSON reporter, count annotations |
| 17 | Replay tests do not cover ranking, focus, 320px, link count | Major | sre ×2 | Accept | read specs | plan: pytest for ranking + templates; owner visual checks |
| 18 | `tom-find-contact-docs` encodes the two-tap envelope; will change when fixed | Major | sre-b, sre | Accept | spec lines 37-68 | plan: expected difference, not a regression |
| 19 | Specs default to live `https://dpdict.net` | Major | sre ×2, cost | Accept | `baseURL` default in every spec | plan: always `BASE_URL=http://127.0.0.1:8080`, `--workers=1` |
| 20 | One asset change re-versions every CSS/JS file (one digest) | Major | cost-b, sre-b | Accept as note | `main.py:123-151` | plan: ship in one deploy |
| 21 | `web-agent-testers/` should not be committed; generated specs/screenshots rot | Blocker | debt ×2 | Accept | untracked; specs say "do not edit by hand" | spec F8: gitignore the whole folder |
| 22 | Settings labels / visible icon labels are persona literalism; checkbox state already exposed | Major | contrarian ×2 | Accept | `home.html:191-259` | spec: not included |
| 23 | Example translations, suggestion spinner, 30 s timeout are noise | Nit | contrarian ×2, sre ×2 | Accept | no translation column; one-off | spec: not included |
| 24 | Taller tabs/footer squeeze the 100vh desktop shell | Major | compat-b | Accept as risk | `home.css:101` | plan: owner checks desktop |
| 25 | Change also reaches ru.dpdict.net if deployed from this tree | Major | compat-b | Escalate→assumption | no ru template in repo | spec assumptions |
| 26 | Tooltip `white-space: nowrap` overflows 320px | Nit | ux-b | Accept | `home.css:609` | spec F3: `max-width` on the Velthuis tooltip |
| 27 | Server metrics cannot show a fix | Major | sre-b | Reject | the fixes are client-side; tests + visual check are the proof | — |
| 28 | Pre-existing N+1 queries in the render loop | Nit | cost-b | Reject (out of scope) | `toolkit.py:157-159` | — |
| 29 | `test_deep_link_pending.py` asserts the first `@media (max-width: 750px)` comes before `html.search-pending` in home.css; new CSS must keep that order | Major | compat | Accept | `test_deep_link_pending.py:71` | spec constraints; plan places new rules |

## Counts

12 Goldfish ran, 0 stalled, all 12 returned within the 15-minute cap.
29 deduplicated findings: 24 accepted (including "in part", "as note",
"as risk" and #9 "different fix"), 4 rejected (#12, #13, #27, #28),
1 escalated and turned into a spec assumption (#25).

## Owner direction during the gate

Owner (2026-12-14): "we can always build your suggestions, test it out in the
web app and test it out in golden dict. And if we don't like it, just ditch it."
So no architecture forks were put to the owner; each fork has a pick and its
alternatives in the spec, and the owner judges the picks live.
