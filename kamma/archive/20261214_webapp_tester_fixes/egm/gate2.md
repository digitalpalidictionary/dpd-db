# Gate 2 — spec review

Backend: omp CLI, the workhorses group (owner's R1 answer). omp lists it as
`magpie/group/workhorses-no-claude`; `magpie/group/workhorses` returned
"not found". Smoke probe passed (read `kamma/workflow.md`, first line, 2 s).
4 Goldfish in parallel: comprehension ×2 (`raw/g2_comprehension_a.md`,
`_b.md`), design critic ×2 (`raw/g2_design_a.md`, `_b.md`). Watchdog
(300 s no growth): no stall; all 4 returned (`raw/watchdog.log` 20:10:43).

Note: while the reviewers ran, the agent made two small spec edits (a
test-order constraint and the Gate-1 counts). Reviewer `comprehension_b`
read the earlier text, which explains its findings #1 and #2 below. No
other edits happened during the review.

## Disposition

| # | Finding (deduplicated) | Sev | Raised by | Decision | How checked | Where fixed |
|---|---|---|---|---|---|---|
| 1 | Spec counts (28/23) disagree with gate1.md (29/24) | Major | comp-b | Accept (already fixed mid-review) | spec Review record | spec |
| 2 | Gate-1 #29 (CSS order test) missing from spec | Major | comp-b | Accept (already fixed mid-review) | spec Constraints | spec |
| 3 | F2: no CSS variable differs between themes; "one rule, existing variable" unproven | Blocker | all 4 | Accept | `dpd-variables.css` has one value per variable; computed WCAG contrast of `--primary-alt`: 4.24 light, 4.10 dark, 1.96 vs `--primary` | F2 names `--primary-alt`, gives numbers, `outline-offset` keeps ring on page background |
| 4 | F5 fails for capitalised input ("Mettā") and a trailing dot; NOCASE lookup still matches | Blocker | all 4 | Accept | `toolkit.py:101` no casefold; `:119-121` NOCASE and `q + "."` | F5 uses `q.rstrip(".").casefold()` and `lemma_clean.casefold()` |
| 5 | F3: iOS Safari does not focus `<button>` on tap, so the hover-media wrap would make "?" unreachable on iPhone | Blocker | design ×2 | Accept | known WebKit behaviour; "?" has no JS (`home.html:134-160`) | F3 limits the hover-media rule to links; buttons and spans keep hover |
| 6 | F3: the 🌐 span tooltip would become unreachable | Major | comp-a, design-b | Accept | `home.html:100-104` span | same fix as #5 |
| 7 | F3 fixes only the envelope; RSS has the same two-tap and new-tab pile-up | Major | design-b | Accept | `home.html:92-99` | F3 names both targets |
| 8 | F3: `[data-title]` hover tooltips (footer, play) have the same pattern | Major | design-a | Accept | identity `[data-title]:hover::after` | F3 adds webapp-only `@media (hover: none)` rule |
| 9 | F3: `max-width` without `white-space: normal` clips the Velthuis tooltip | Major | design-a | Accept by removal | the tooltip lines are short (`aa > ā`) and separated by `<br>`; no overflow measured. Gate-1 #26 reversed | removed from F3 |
| 10 | F4: `flex-wrap` inside `.tab-buttons` in a non-wrapping `.top-controls` stacks tabs 3–4 rows and squeezes the icons below 24px; second-row borders undefined | Major | design ×2 | Accept | `home.css:171-182` | F4 wraps `.top-controls`, icons on own row, full tab borders |
| 11 | F4: 577–660px band overflows with no rule | Nit | design-a | Reject | below 750px only 3 icons show (`home.css:1107-1109`): ~411 + ~130 px fits in 577 | F4 states the arithmetic |
| 12 | F1: `#dpd-tab a.dpd-button` beats `a.dpd-button.play.small` (1.1em table play buttons) | Major | design ×2, comp-b | Accept | `identity/css/dpd.css:625-637` | selector `#dpd-tab .button-box > a.dpd-button` |
| 13 | F1: `.clear-history-button` is already 24px (later rule wins) | Major | comp-a, design-a | Accept | `home.css:671-686` | dropped from F1, dead rule listed as not included |
| 14 | F6 lists 11 templates; `spelling_summary.html` also has "►" | Major | comp-a | Accept | `grep -c ►` = 12 files | F6 lists 12 |
| 15 | F7 races lazy panels (scroll before content) | Major | design ×2, comp-a | Reject | `openPanels`/`fillPanel` fill synchronously from `appState.dpd.panels` (`app.js:1470-1492`); no fetch | F7 states why timing is safe |
| 16 | F7 `block: "nearest"` leaves a tall section showing only a sliver | Major | design-a | Reject | CSSOM View: if the element is taller than the scrollport and its bottom is outside, "nearest" aligns its top | F7 states the behaviour |
| 17 | F9 ignores the whole folder against the handoff's advice | Nit | all 4 | Accept | `HANDOFF.md:162-164` | F9 ignores `runs/`, `run/`, `report/` only |
| 18 | F6 does not answer the sighted ambiguity | Nit | design-b | Accept (wording) | REPORT #4 | F6 says F5 and the summary meanings answer it |
| 19 | Grammar table cramped at 320px dropped without a reason | Nit | design-a | Accept | `div.dpd { overflow: auto }` (`identity/css/dpd.css:14-22`) | Not included, with reason |
| 20 | R3 order/risks only in plan; spec should say so | Nit | comp-b | Accept | — | Overview points to `plan.md` |
| 21 | F8 "new first line" vs "existing first line stays" contradiction | Nit | comp-a | Accept | — | F8 says "prepend before" |
| 22 | Line-number drift (`toolkit.py:100` vs `:101`, etc.) | Nit | comp-b | Accept in part | normalisation is line 101 in the current file; sort lines updated to 149-155 | spec |
| 23 | `<repo root>` in Overview reads as the wrong base | Nit | comp-b | Accept | — | Overview says "relative to the repo root" |

## Counts

4 Goldfish ran, 0 stalled, 4 returned. 23 deduplicated findings: 20 accepted
(including "already fixed", "by removal", "wording", "in part"), 3 rejected
(#11, #15, #16), 0 escalated. Owner away (R10): no question rounds; the
spec's "Decisions made while the owner was away" lists every pick.
