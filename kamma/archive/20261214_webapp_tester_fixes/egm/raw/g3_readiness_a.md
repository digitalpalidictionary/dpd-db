<!-- exit 0; model group/workhorses-no-claude -->

## Blocker

**1. Task 3.2's new assertion cannot pass — meta tag already contains the description.**
Evidence: `exporter/webapp/templates/home.html:8` renders `<meta name="description" content="{{ site.description }}" />` with `site = SITE_FACTS` (`main.py` ~165; `site_facts.py:17-20`), while `test_startup_template.py:30-39` renders the full `home.html` and the plan adds `assert (SITE_FACTS["description"] in output) == welcome` to that parametrized test. The description string appears in every render, so all six `welcome=False` cases fail. The implementer must invent a scoped assertion (a decision the plan didn't make), and the 3.2 revert proof ("removing the new line makes the welcome=True case fail") is meaningless as written.
Fix: assert the rendered paragraph, e.g. `f'<p class="message">{SITE_FACTS["description"]}</p>' in output` (the string has no autoescape-affected characters), or check description presence only for `welcome=True`.

## Major

**2. The plan's own tasks use commands its "Executor rules" forbid.**
Evidence: rules say "Allowed commands (and only these, beyond reading files)", yet task 1.1 needs `mkdir -p` and `cp -r`; 1.3 needs `cp` into `artifacts/`; 1.5 and 6.4 need `grep -c`; the plan's Note plus tasks 1.1, 1.5, 2.4, 3.3, 4.4 and 6.4 need `git status --porcelain`, `git diff --stat`, `git check-ignore`. An obedient executor stalls at 1.1 and must invent which commands are really permitted.
Fix: extend the allowed list explicitly (read-only git inspection plus `mkdir`/`cp`/`grep` for scratch and artifact paths).

## Nit

- **3.** Spec F1 (`spec.md` "F1") says `.footer-pane a` gets `min-height: 24px`; plan 4.1 omits it (only `inline-block; padding: 2px 0; line-height: 20px` = exactly 24px). Harmless today, but spec and plan disagree — plan is authoritative, align them.
- **4.** Line cites off by one: spec says the `q` normalisation is at `toolkit.py:101` (actual 102); plan says the `/gd` summary block is `home_simple.html:24-26` (`{{ summary|safe}}` is line 25). Both quote the code, so no real ambiguity.
- **5.** `measure.json` schema is only partially specified (1.4 lists measurements but not key names; 4.2/4.3 add `tooltipVisible`, `declensionVisible`, `target` entries). Implementer invents JSON keys — acceptable but undocumented.
- **6.** 4.2 reruns `node measure.mjs phase4`, overwriting 4.1's output folder before 4.4's "keep that folder" run; use distinct labels or rely on the 4.4 rerun.

## Run against the code (verified clean)

Selectors and hooks all exist as the plan claims: `home.css:455-471` dead rule, `:478` 576-block with the `.tab-buttons` rule at 479-485 and `#search-form .small-button` (1.3em) inside it, `:617` `.help:hover .tooltip`, `:671-685` later clear-history rule; `home.html` has `.top-controls`/`.header-controls`, four `.tab-link`, `#search-help-button`, `#font-size-down/up`, `.footer-pane a`, envelope `forms.gle` link with `target="_blank"` and no aria-label, RSS link already `aria-label="RSS feed"`; `dpd.js` has the exact toggle→close/active insertion point for 5.1; `toolkit.py:102` and the single `sorted(headword_results, key=pali_sort_key)` call match 2.2; `lemma_clean` is a `cached_property` returning str (`models.py:1308-1310`); `lemma_1_` underscores spaces/dots (`models.py:1300`); `openPanels` is synchronous (`app.js:1483-1493`); `/search_json` returns `summary_html`; `/gd` matches `main.py:278-307`; the CLAUDE.md prune line exists; `test_deep_link_pending.py:71` and `test_startup_template.py:39` match their citations.

## Unverified (file budget exhausted)

`dpd_headword.html:1280` (`#declension_…` id), the `.button-box` wrapper, summary-link `href` format (`#metta_1`, `#mettā`) in `dpd_summary.html`, the 12 templates' `►` anchors, `REPORT.md` annotation expectations, and `web-agent-testers/tests` shape — the plan's Phase-1/2/5 verifies depend on these; a wrong href format would force invented assertions in 2.1.