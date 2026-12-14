# Gate 3 — implementation-readiness audit of plan.md

Backend: omp CLI, the workhorses group (`magpie/group/workhorses-no-claude`),
read tool only, no context files. Already probed in Gate 2.
2 Goldfish in parallel (`raw/g3_readiness_a.md`, `raw/g3_readiness_b.md`),
same brief. Watchdog: no stall; both returned (`raw/watchdog.log` 20:28:58).
No edits were made to the plan while they ran.

## Disposition

| # | Finding (deduplicated) | Sev | Raised by | Decision | How checked | Where fixed |
|---|---|---|---|---|---|---|
| 1 | 3.2's new assertion `SITE_FACTS["description"] in output` matches the `<meta name="description">` and `og:description` tags on every render, so all `welcome=False` cases fail | Blocker | a, b | Accept | `home.html:9,13` render `{{ site.description }}` | plan 3.2 asserts the whole `<p class="message">…</p>` |
| 2 | Executor rules list "only these" commands, but tasks need `mkdir`, `cp`, `grep`, `git status/diff/check-ignore`, `npx playwright --version` | Major | a, b | Accept | plan text | Executor rules extended (`npx playwright` was already allowed) |
| 3 | Spec F1 gives `.footer-pane a` a `min-height: 24px`, plan 4.1 does not | Nit | a, b | Accept | both files | plan 4.1 and spec F1 now identical |
| 4 | Tab `min-height: 28px` with padding is ~37px under content-box; intent unclear | Nit | b | Accept | `.tab-link` has no box-sizing | plan 4.1 and spec F1 add `box-sizing: border-box` |
| 5 | `measure.json` key names unspecified | Nit | a | Accept | plan 1.4 | layout block added to 1.4 |
| 6 | 4.2 reruns `measure.mjs phase4`, overwriting 4.1's output | Nit | a | Accept | plan 4.1–4.4 | labels `phase4-sizes`, `phase4-focus`, `phase4-tooltips`, `phase4-final` |
| 7 | "after the `.search-box:focus` rule" matches the light and the dark rule | Nit | b | Accept | `home.css:291`, `:353` | plan 4.2 names `home.css:291-293` |
| 8 | Normalisation line is `toolkit.py:102`, not 101 | Nit | a | Reject | `grep -n` shows line 101 | — |
| 9 | `#dpd-tab .button-box > a.dpd-button` not verified | Nit | b | Reject (verified) | `dpd_headword.html:19` `<div class="button-box">` with the `<a class="dpd-button">` links as direct children (lines 20-48) | — |

## Counts

2 Goldfish ran, 0 stalled, 2 returned. 9 deduplicated findings: 7 accepted,
2 rejected (#8, #9), 0 escalated. After the fixes, no Blocker or Major
remains open.
