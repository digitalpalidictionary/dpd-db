# Spec — webapp fixes from the AI tester findings (dpdict.net)

No GitHub issue yet. Commit subjects need one (`#<issue> webapp: …`); ask the
owner for the number before the first commit.

## Overview

On 2026-12-14 three AI tester personas (desktop Chrome; iPhone SE at 320px,
WebKit; Galaxy S24 with increased contrast) used the live webapp
https://dpdict.net. Their findings are in `web-agent-testers/REPORT.md` and
`web-agent-testers/HANDOFF.md` (paths relative to the repo root), with 7
replayable Playwright tests in `web-agent-testers/tests/`. This thread fixes
the findings that the code confirms and that are worth fixing, and drops the
rest with a reason. The order of work, the risks per step and the exact
checks live in `plan.md`.

The webapp is the FastAPI app `exporter/webapp/main.py`. Its page is
`exporter/webapp/templates/home.html` (+ `welcome.html`, the 12
`*_summary.html` result rows), styled by `exporter/webapp/static/home.css`
(webapp-only) and `exporter/webapp/static/dpd.css` (generated, see below),
with scripts `static/app.js`, `static/home.js`, `static/dpd.js`. Search results
are built by `make_dpd_html` in `exporter/webapp/toolkit.py`.

Shared pieces (important for side effects):
- `identity/css/dpd.css` is the master entry stylesheet. `tools/css_manager.py`
  copies it to `exporter/webapp/static/dpd.css` on every webapp start AND into
  every GoldenDict export. Never edit the generated webapp copy; never put
  webapp-only sizing into the identity file.
- Colour variables live in `identity/css/dpd-variables.css` (`--light`,
  `--dark`, `--primary`, `--primary-alt`, …). They have ONE value each; dark
  mode works by `.dark-mode …` rules that swap which variable an element uses.
- `make_dpd_html` and the `*_summary.html` templates also serve `/gd`
  (`main.py:278-307`), the HTML route that GoldenDict and MDict users add as
  an online dictionary source. `/gd` renders `home_simple.html` with `dpd.css`,
  `home_simple.css` and the text of `static/dpd.js` inlined. It does NOT load
  `home.css`.

## Request lines

R1. "use omp freebees for subegents"
    Answer (user, 2026-12-14): "so when you want stronger models use magpie workhorses"
R2. "Read … web-agent-testers/HANDOFF.md and web-agent-testers/REPORT.md in this repo. Three AI testers used dpdict.net and left findings, screenshots, and 7 replayable Playwright tests."
R3. "Make a fix plan from the handoff: inspect the webapp code first, list the files you would change per fix, the order, risks, and how each fix gets verified."
R4. "Wait for my go-ahead before editing any code."
R5. "Hard rules: dpdict.net is live — never submit the feedback form or any form that messages real people."
R6. "Do not npm install in the repo root (Python repo); replay tests in a scratch folder as the handoff describes."
R7. "Listen, you don't have to agree with the findings. … only whats genuinely useful must make it into the plan. but i think it makes some valid points."
R8. "Listen, we can always build your suggestions, test it out in the web app and test it out in golden dict. And if we don't like it, just ditch it."
R9. "there's a feedback button inside every dpd entry. inside there are links to google forms etc"
    Answer (agent reading, 2026-12-14): the on-site feedback route already exists in every entry, so F8 drops the home-page contact link and keeps only the "what DPD is" line. Owner can overrule.
R10. "Please keep going until you are absolutely finished with the plan. I will only see it tomorrow morning so don't stop for anything"
R11. "dont touch the order, it's pali alphabetical order."
    Answer (user, 2026-12-14): F5 (exact form first) is dropped; search results keep Pāḷi alphabetical order.
R12. "list briefly all the changes suggested."
R13. "A7 needs to be tabular veldhuis > pali 3 columns. right now its messy" (owner test of the "?" help box, 2026-12-14)
R14. "4 is off the left hand side of the screen" and "the bottom settings and history are still inacessible in horizontal mode" (owner phone test, 2026-12-14)
    Answer (user, 2026-12-14): "leave the horiontal phone mode. dont try to fix for it"

## What it should do

Each fix names its files. Choices with more than one fair answer are listed
under "Decisions made while the owner was away" with their alternatives.

### F1 — Tap targets at least 24px (finding 1)
WCAG 2.2 AA (2.5.8) asks for 24×24 CSS px. Measured by the testers: tabs
18px high, entry buttons 21px, "?" 20.8px, "− / +" 21px, footer links 20px.
All edits in `home.css`:
- `.tab-link`: add `box-sizing: border-box; min-height: 28px; padding: 4px 6px;`
  (28px is the whole tab including border; 6px keeps the browser's default
  side padding, so tab widths barely change).
- `.small-button` ("?", "−", "+"): add `min-width: 24px; min-height: 24px;`.
  In the `@media (max-width: 576px)` block, the rule `#search-form .small-button`
  sets `width: 1.3em; height: 1.3em` and must get the same two minimums, or it
  undoes them on phones.
- `.footer-pane a`: add `display: inline-block; box-sizing: border-box;
  min-height: 24px; padding: 2px 0; line-height: 20px;`, so each link box
  is 24px high.
- Entry buttons: one new rule
  `#dpd-tab .button-box > a.dpd-button { min-height: 24px; box-sizing: border-box; display: inline-flex; align-items: center; }`.
  It matches only the buttons in an entry's button row (grammar, examples,
  declension, feedback, and the big play button). It does not match the small
  round play buttons inside tables (`a.dpd-button.play.small`, deliberately
  1.1em) or the close buttons inside panels. It must not repeat colours,
  border or hover from the identity rule. A comment says WHY it lives here:
  GoldenDict exports keep the compact size.
- Not changed: the clear-history "×" (its later rule, `home.css:671-686`,
  already makes it 24px); inline text links inside paragraphs and the summary
  result links (WCAG exempts inline links).

### F2 — One visible keyboard focus ring (finding 10)
Today `.search-box` and `.tab-link` set `outline: none`. The search box only
changes its border colour on focus (measured 1.6:1).
- `home.css`: one rule
  `button:focus-visible, a:focus-visible, input:focus-visible, select:focus-visible, .search-box:focus-visible, .tab-link:focus-visible { outline: 2px solid var(--primary-alt); outline-offset: 2px; }`.
- `--primary-alt` (`identity/css/dpd-variables.css:14`, hsl 205 100% 40%) has
  the same value in both themes. Contrast against the page background,
  computed with the WCAG formula: 4.24:1 on the light background and 4.10:1
  on the dark one. Both pass the 3:1 a focus ring needs. The 2px offset puts
  the ring on the page background, not on the element's own colour (an active
  tab is `--primary`, and `--primary-alt` on `--primary` is only 1.96:1).
  So one rule serves both themes, and no dark-mode copy is needed.
- Mouse clicks do not show the ring (that is what `:focus-visible` means).

### F3 — Header links and tooltips on touch screens (finding 6)
Today `.help:hover .tooltip { visibility: visible }` (`home.css:617`) shows
every tooltip on hover. On iOS, a tap on a LINK whose hover state reveals
content counts as "hover" only, so the 📧 envelope and the RSS icon need two
taps. Each tap on their `target="_blank"` links opens one more tab.
- `home.css`: split the hover rule.
  - Buttons and spans keep it everywhere:
    `button.help:hover .tooltip, span.help:hover .tooltip { visibility: visible; }`.
    The "?" Velthuis help and the 🌐 language icon keep working exactly as
    today on touch screens (iOS Safari does not focus buttons on tap, so
    focus alone would not open them).
  - Links show their tooltip only where real hover exists:
    `@media (hover: hover) { a.help:hover .tooltip { visibility: visible; } }`.
  - Keyboard focus also shows any tooltip:
    `.help:focus-visible .tooltip { visibility: visible; }`.
  - Entry and footer `data-title` tooltips come from the identity rule
    `[data-title]:hover::after` (in the generated `dpd.css`). Add a
    webapp-only `@media (hover: none) { [data-title]:hover::after { content: none; } }`
    so a tap on a footer link or the play button is never eaten by a tooltip.
- `home.html`: the envelope link gets `target="dpd_email_updates"` and the RSS
  link `target="dpd_rss"` instead of `_blank`, so repeat taps reuse one tab.
  The envelope also gets `aria-label="Email updates"` (the RSS link already
  has `aria-label="RSS feed"`).
- Assumption (unverified): with the hover reveal gone on touch screens, iOS
  opens these links on the first tap. Playwright's WebKit with touch emulation
  may not reproduce iOS hover emulation, so the owner confirms on a real phone.

### F4 — All four tabs visible at 320px (finding 3)
Today `.top-controls` (`home.css:171-176`) is one non-wrapping flex row: the
tab strip on the left, the icon cluster on the right. At ≤576px the tab strip
scrolls sideways with its scrollbar hidden on purpose (`home.css:479-485`), so
"Database Query" sits 123px off-screen. Below 750px the History and Settings
buttons are hidden, so the icon cluster holds 📧, RSS and 🌐.
- In the `@media (max-width: 576px)` block of `home.css`, replace the
  `.tab-buttons` rule with a two-row header:
  - `.top-controls { flex-wrap: wrap; }`
  - `.header-controls { order: -1; width: 100%; justify-content: flex-end; }`
    (the icons get their own row at the top, right-aligned, at full size).
  - `.tab-buttons { width: 100%; flex-wrap: wrap; gap: 2px; }`
  - `.tab-link { border-width: 1px; border-radius: 7px; }` (each tab gets
    a full border and rounded corners, so a second row of tabs reads as
    buttons and not as clipped tab tops).
- Between 577px and 750px nothing changes: the four tabs (about 411px at
  0.8em) plus three icons (about 130px) fit in one row.

### F5 — (dropped) Search order
Dropped by the owner (R11): results stay in Pāḷi alphabetical order
(`pali_sort_key(lemma_1)` in `make_dpd_html`). `exporter/webapp/toolkit.py`
is not touched. The fix ids F6–F9 keep their numbers.

### F6 — One link per result row for keyboard and screen readers (finding 4)
All 12 `*_summary.html` templates (`abbreviations_other_summary`,
`abbreviations_summary`, `deconstructor_summary`, `dpd_summary`,
`epd_summary`, `grammar_summary`, `help_summary`, `manual_variant_summary`,
`root_summary`, `see_summary`, `spelling_summary`, `variant_summary`) end each
row with a "►" link to the same anchor as the word link.
- Add `aria-hidden="true" tabindex="-1"` to the "►" link in all 12. Screen
  readers and the Tab key then meet one link per row. "►" stays visible and
  tappable as the right-hand target.
- This answers the screen-reader and keyboard half of finding 4. The sighted
  half ("metta 1 / metta 2 / mettā look alike") is left as is: the order is
  Pāḷi alphabetical by design (R11), and each row already shows part of
  speech and meaning.
  The "metta grammar" row is a different result type and stays.

### F7 — An opened entry section scrolls into view (finding 5, narrowed)
Desktop keeps its three-column layout with the inner scrolling pane: that is
the design, not a bug. When a reader opens "declension" near the bottom of the
pane, the opened section starts below the visible area.
- `static/dpd.js` (delegated click handler, `dpd.js:58-106`): after the
  toggle, if the target no longer has the `hidden` class, call
  `target.scrollIntoView({ block: "nearest" })`. Do nothing on close.
- Timing is safe: `window.openPanels` (`app.js:1482-1492`) fills the panel
  synchronously from `appState.dpd.panels`, which arrived with the search
  response. The content is in place before the scroll.
- `block: "nearest"` scrolls the least needed: a short section is brought up
  until its bottom is visible; a section taller than the pane is aligned to
  its top (CSSOM View "nearest" rule). A section that is already fully
  visible does not move.
- This script is also inlined into `/gd`, so GoldenDict gets the same
  behaviour. The owner checks it there.

### F8 — Say what DPD is, on the empty home page (finding 8)
- `templates/welcome.html`: prepend, before the existing "Search for Pāḷi or
  English words above…" paragraph, `<p class="message">{{ site.description }}</p>`
  ("Digital Pāḷi Dictionary (DPD) is a free Pāḷi-English dictionary with
  roots, compound breakdowns, inflected forms and examples from the Pāḷi
  canon.", `exporter/webapp/site_facts.py:17-20`). It only restates a fact the
  site already publishes (project rule: public copy). `site` is a template
  global (`main.py:165`).
- No new contact link (R9): every entry has a "feedback" button whose panel
  links to the feedback forms, and the welcome text links to the docs.
- The "Search for Pāḷi or English words above" paragraph stays;
  `tests/exporter/webapp/test_startup_template.py:39` asserts it.

### F9 — Keep the bulky tester output out of git
- `.gitignore`: add `/web-agent-testers/runs/`, `/web-agent-testers/run/`
  and `/web-agent-testers/report/` (screenshots, logs, browser state: 13 MB). Later, at the owner's request (2026-12-14), the whole tester folder was removed from the repo. Its two write-ups and the 7 replay tests and traces now live in `artifacts/web-agent-testers/` of this thread, and the pictures were deleted. The ignore lines stay, for the next run of the testers.
  `tests/`, `traces/`, `REPORT.md` and `HANDOFF.md` stay committable, as the
  handoff suggests. Whether to commit them is the owner's call at commit time.

### F10 — Velthuis help box as a table (R13)
The "?" help box (search box and Bold Definitions search, both in `home.html`) listed the ten Velthuis pairs as text with line breaks. It is now a table of three columns: what to type, ">", the Pāḷi letter. Style: `.velthuis-table` rules in `home.css`. The box keeps its tooltip behaviour (F3).

### F11 — Bold Definitions help box on phones (R14)
In the stacked layout (750px and narrower) the Bold Definitions "?" help box opens upward from the button's left edge (rule in the 750px block of `home.css`). Before, it ran off the left edge, and opening it downward cut it off at the bottom of the pane. On desktop it is unchanged. Checked by screenshot at 448px, 700px and 1280px.

Owner decision (2026-12-14): do not fix the phone held sideways. The Settings and History panes cannot be scrolled to the bottom there, because the page is as tall as the full screen and Chrome's bottom bar covers the lower part. The first attempt (`100dvh`, scrolling settings pane) was removed again at the owner's request.

### F12 — Fixes from the review (2026-12-14)
Three reviewers (an independent Claude agent, CodeRabbit, and an omp reviewer on the power-houses models) read the change. Real findings, all fixed:
- F8 did not show in the live page. `app.js` rewrites the welcome text on load from its own copy. The copy now has the description line, read from `window.DPD_DESCRIPTION` (set in `home.html` from the site facts). A test checks both pieces. Seen working in a browser.
- F3 removed the tooltip of the Database Query "fetch all fields" help, which is a label. Hover and keyboard focus on its checkbox now show it again (`label.help` rules in `home.css`).
- The envelope and RSS links got `rel="noopener"`, because a named tab does not get it for free.
- F2: the ring did not show on the ten settings switches, because their checkbox is invisible. The ring now goes on the slider next to it.
- F11: the Bold Definitions help box was also cut off at 577–750px wide. The rule moved from the 576px block into the existing 750px block.
Declined: the focus ring in the language menu (the menu opens only on a mouse click on an icon that the keyboard cannot reach, so the case is rare and was there before); the `<table>` inside the button (invalid HTML in theory, works in every browser, and the accessible name is unchanged from before); scrolling on summary buttons (follows the spec and does nothing when the panel is already in view).

## Not included (with reasons)

- Shortening the "search placeholder": the search box has no placeholder.
  The sentence is welcome text (`welcome.html:1`).
- English translations beside examples: the db stores only Pāḷi examples and
  citations (`example_1`, `source_1`, `sutta_1`). There is nothing to show.
- Turning the desktop inner pane into page scroll: it is the three-column
  layout (body `height:100vh; overflow:hidden`). Phones (≤750px) already
  scroll the whole page. F7 covers the real pain.
- The cramped grammar table at 320px: each entry box (`div.dpd`,
  `identity/css/dpd.css:14-22`) already has `overflow: auto`, so a wide table
  scrolls sideways inside it. Changing table layout would also change
  GoldenDict.
- Settings labels that state on/off, and visible text labels on the icon
  buttons: the switches are native checkboxes whose state screen readers
  already announce, and labels would crowd the 320px header. The icon
  buttons already have tooltip names.
- Suggestion items as buttons / tap feedback: a tap already starts the search
  and shows the loading state on the search button (`app.js:1644-1650`).
- The one 30-second home-page load: seen once, and an immediate retry worked.
- The docs site header truncation: that is the mkdocs theme on
  docs.dpdict.net, a separate site.
- Glossing "CST", "Velthuis", "niggahīta"; changing the footer version label:
  Velthuis has its "?" help, and the footer version is the release that
  "how to cite" asks readers to quote.
- Refactoring the 12 summary templates into one macro; the dead first
  `.clear-history-button` rule (`home.css:455-471`); the pre-existing
  per-headword queries in `make_dpd_html`.

## Decisions made while the owner was away (provisional)

The owner asked for no stops (R10) and said picks can be built, tried in the
webapp and GoldenDict, and dropped if disliked (R8). Each pick below is
provisional until the owner confirms it (first task in `plan.md`).

1. Tap-target size. Options: (a) 24px minimum, 28px tabs — meets WCAG 2.2 AA
   and keeps entries dense; fails if readers still miss taps on phones.
   (b) 28–32px for everything, as the handoff proposed — easier to hit;
   fails by making every entry's button row taller for daily desktop users.
   (c) Bigger only on touch screens (`@media (pointer: coarse)`) — desktop
   untouched; fails on touch laptops and adds a second set of rules.
   Pick: (a). Risk: may feel too small to the owner on a phone.
2. Tabs at 320px. Options: (a) icons on their own row, tabs wrap below with
   full borders; fails if the extra header row costs too much space.
   (b) keep the sideways scroll, show a scrollbar or fade cue; fails because
   "Database Query" stays hidden until scrolled. (c) shorter labels under
   576px ("Bold Defs", "Translations", "Query") with full accessible names;
   fails if the short names are unclear. Pick: (a). Risk: two extra header
   rows on the smallest phones.
3. The duplicate "►" link. Options: (a) keep it visible, hide it from screen
   readers and the Tab key; fails if sighted readers still find two links
   confusing. (b) remove "►" and enlarge the word link; fails by removing the
   right-hand tap target daily users know. Pick: (a).
4. Touch tooltips. Options: (a) hover reveal on links only for real-hover
   devices, buttons unchanged, named link targets; fails if iOS still delays
   the first tap for another reason. (b) visible text labels on the icons;
   fails at 320px for space. (c) a small script that toggles tooltips on tap;
   fails by adding script state for little gain. Pick: (a).
5. Tester folder in git. Options: (a) ignore `runs/`, `run/`, `report/` only;
   (b) ignore the whole folder; (c) ignore nothing. Pick: (a), as the
   handoff suggested. Risk: generated tests in git rot if nobody re-runs them.
6. Home-page contact link. Dropped after R9. Option to restore: one line
   linking `https://docs.dpdict.net/contact/`.

## Assumptions & uncertainties

- Verified facts (read from source or the live db, 2026-12-14): see
  `egm/brief.md` "Facts verified", plus: `/gd` shares `make_dpd_html`,
  `dpd.js` and the summary templates (`main.py:168-173, 278-307`); 0 lookup
  keys ending in "." carry headwords; `openPanels` is synchronous; the later
  `.clear-history-button` rule sets 24px; 12 summary templates carry "►";
  focus-ring contrast numbers above.
- Gate-1 Goldfish findings accepted into this spec (full table in
  `egm/gate1.md`):
  - Blocker: pill sizing must stay out of `identity/css/dpd.css` (GoldenDict).
  - Major: the ≤576px `.small-button` rule undoes a global size change.
  - Major: taller tabs worsen the 320px overflow, so F1 and F4 ship together.
  - Major: the focus ring must cover tabs and buttons, not only search.
  - Major: CSS alone cannot make a `target=_blank` link both show a
    tooltip and open in one tap. Hence F3's link-only hover rule and named
    targets.
  - Major: removing "►" would shrink the tap target. Hence F6 hides it from
    assistive tech instead.
  - Major: the replay tests exit 0 whether or not a size bug is fixed; only
    their "known bug" / "bug fixed" annotations show it, and they do not test
    focus, 320px or link count. Hence pytest checks plus the
    annotation count.
  - Major: `tom-find-contact-docs` encodes the two-tap envelope, so it will
    behave differently after F3. Expected change, not a regression.
  - Major: every replay spec defaults to the live site. Hence the replay
    always sets `BASE_URL` to the local server.
  - Major: `test_deep_link_pending.py` checks rule order in `home.css`.
- Gate-2 Goldfish findings fixed in this spec (full table in `egm/gate2.md`):
  F2 names its variable; F3 keeps the
  "?" and 🌐 tooltips on touch and covers RSS and `data-title`; F4 wraps the
  whole header; F1 spares the small play buttons and drops the clear-history
  button; F6 covers 12 templates; F7's timing and tall-section behaviour are
  stated; F9 follows the handoff.
- Assumption: the F3 change removes the iOS two-tap. Only a real iPhone can
  confirm it.
- Assumption: ru.dpdict.net is not served from this tree. No Russian
  template of `home.html` exists here, and `changeLanguage` swaps the host.
  If it is, it gets the same CSS changes.
- Uncertain: whether the AI tester's "320px" matches a real device (the
  iPhone SE 2/3 is 375 CSS px). Check both widths.
- Every CSS/JS change re-versions all assets at once (one digest,
  `main.py:123-151`). Ship all fixes in one deploy.

## Constraints

- Never submit any form on dpdict.net or any site that messages real
  people (R5). The replay test `tom-open-feedback` only opens the panel.
- No `npm install` in the repo root (R6). Replays run in a scratch folder
  outside the repo, against a local server.
- `identity/css/dpd.css`, `identity/css/dpd-variables.css` and the generated
  `exporter/webapp/static/dpd.css` are not edited.
- In `home.css`, the first `@media (max-width: 750px)` must stay before the
  `html.search-pending` rules (`tests/exporter/webapp/test_deep_link_pending.py:71`).
- Touched Python files pass `ruff check`, `ruff format` and `pyright`
  (tests need `--project /dev/null`). `just typecheck` passes.
- Code edits wait for the owner's go-ahead (R4).
- `plan.md` always carries a `## Model Strategy` table.

## How we'll know it's done

1. pytest, new and extended tests, plus the whole `tests/exporter/webapp/`
   suite green:
   - every "►" link in the 12 `*_summary.html` files carries
     `aria-hidden="true"` and `tabindex="-1"`.
   - the empty home page shows the site description
     (`test_startup_template.py`).
2. The replay of the 7 tests against the local server: every size "known
   bug" annotation from the baseline run now reads "bug fixed". No test
   newly fails, except the expected `tom-find-contact-docs` envelope step.
3. Screenshots from the local server at 320px, 375px and desktop, light and
   dark: all four tabs visible at 320px with no overlap; Tab-key focus shows
   a ring on search, tabs and buttons.
4. Owner checks: on a real phone the envelope opens on the first tap and "?"
   still shows the Velthuis help; in GoldenDict (online `/gd` source pointed
   at the local server) opening "declension" scrolls it
   into view, and entry buttons keep their old size.

## Review record

`egm/` holds the brief, every Goldfish report (`egm/raw/`) and one disposition
file per gate. Gate 1: 12 Goldfish on `magpie/group/freebees`, 29
deduplicated findings: 24 accepted, 4 rejected, 1 escalated (`egm/gate1.md`).
Gate 2: 4 Goldfish on the workhorses group (omp id
`magpie/group/workhorses-no-claude`, the R1 answer): 23 findings, 20
accepted, 3 rejected (`egm/gate2.md`). Gate 3: 2 Goldfish on the same group
audited `plan.md`: 9 findings, 7 accepted, 2 rejected (`egm/gate3.md`).
