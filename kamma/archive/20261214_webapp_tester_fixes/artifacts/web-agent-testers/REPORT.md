# dpdict.net — web-agent-testers report, 2026-12-14

Site: https://dpdict.net — personas: nadia (Desktop Chrome, chromium), tom (iPhone SE, webkit, 320px), arjun (Galaxy S24, chromium Android, increased contrast). No feedback form was submitted by any tester.

## Problems, most serious first

1. **Tap/click targets are under 24px everywhere — all three testers, measured.**
   Top tabs are 18px high ("DPD" 41×18, "CST Bold Definitions" 132×18, "Tipiṭaka Translations" 131×18, "Database Query" 107×18); entry pill links (grammar, examples, declension, root family, compound family, frequency, feedback, example) are 21px high; the "?" button is 20.8×20.8; "− / +" font buttons 21×21; footer links 20px high. 31 targets under 24px were counted on nadia's results screen, 14 on tom's entry page.
   Where: https://dpdict.net/ and https://dpdict.net/?tab=dpd&q=metta#metta_1 — all three devices.
   Screenshots: `web-agent-testers/runs/nadia/053.png` ("DPD" tab ringed), `web-agent-testers/runs/nadia/057.png` ("?" ringed), `web-agent-testers/runs/tom/006.png` (grammar pill ringed), `web-agent-testers/runs/tom/010.png` ("?" ringed), `web-agent-testers/runs/arjun/044.png`, `web-agent-testers/runs/arjun/064.png`. Certain: yes, measured with `wat bug size`.

2. **No clear "what is this / get in touch" route on the home page — tom, backed by nadia.**
   Home is a search box plus instructions. The 📧 envelope only reveals "Email updates" (opens an off-site Google Form in a new tab); "more information" opens docs.dpdict.net in another new tab. The only on-site feedback route is a small `feedback` pill on an entry after searching a word. Tom also found the docs header truncated ("Digit…") with contact hidden behind a hamburger menu.
   Where: https://dpdict.net/ ; https://docs.dpdict.net/
   Screenshots: `web-agent-testers/runs/tom/001.png`, `web-agent-testers/runs/tom/013.png`–`016.png`, `web-agent-testers/runs/tom/019.png`, `web-agent-testers/runs/nadia/039.png`. Certain: yes.

3. **Tab strip is clipped on a small phone and needs hidden sideways scrolling — tom; arjun saw the same sideways-scrolling box on every page.**
   At 320px, "Tipiṭaka Translations" is cut to about "Tip… Tran…", the envelope icon is drawn over the cut tab, and "Database Query" is entirely off-screen (123px overflow) until you side-scroll the strip.
   Where: https://dpdict.net/
   Screenshots: `web-agent-testers/runs/tom/001.png`, `web-agent-testers/runs/tom/032.png`. Certain: yes.

4. **Search results are ambiguous and duplicated — arjun and nadia.**
   Each result row has two links to the same anchor (the word on the left, "►" on the right), and "metta 1", "metta 2", "mettā", "metta grammar" all sit close together looking like matches for the same word. Searching the inflected form "mettā" still lists `metta 1` and `metta 2` before `mettā`, so a first tap can open the wrong entry.
   Where: https://dpdict.net/?tab=dpd&q=metta ; https://dpdict.net/?tab=dpd&q=mett%C4%81
   Screenshots: `web-agent-testers/runs/arjun/040.png`, `web-agent-testers/runs/arjun/061.png`, `web-agent-testers/runs/nadia/041.png`. Certain: yes for the duplicates; ranking judgement is arjun's.

5. **The entry reads inside an inner scrolling pane; half of it is below the fold — nadia; tom found the grammar table cramped at 320px.**
   The outer page barely scrolls (16px); the entry list scrolls inside a 717×530px box with no obvious scrollbar/hint. Clicking "declension" expands content well below the pane's visible bottom, cut off mid-row (nadia). On tom's phone the grammar table columns are squeezed together with sort arrows stacked under headings.
   Where: https://dpdict.net/?tab=dpd&q=metta#metta_1
   Screenshots: `web-agent-testers/runs/nadia/050.png`, `web-agent-testers/runs/tom/005.png`. Certain: yes.

6. **Icon-only buttons with no visible labels — nadia and tom.**
   The top-right cluster (clock/History, gear/Settings, envelope, RSS, globe) has no text labels; the envelope also takes two taps (first tap only focuses/shows the "Email updates" tooltip, second opens it, repeated taps pile up duplicate tabs). The accessibility list flagged controls with no name on every screen, though the underlying links do carry alt text ("dpd logo", "GitHub Issues") — so sighted first-timers fare worse than screen readers.
   Where: https://dpdict.net/
   Screenshots: `web-agent-testers/runs/nadia/008.png`, `web-agent-testers/runs/tom/013.png`–`016.png`, `web-agent-testers/runs/nadia/055.png`, `web-agent-testers/runs/nadia/056.png`. Certain: yes for no visible labels.

7. **Settings labels don't say what the current state is — nadia.**
   The right-hand column reads "grammar closed / open", "summary hide / show", "one button at a time off / on" etc., with state shown only by switch position. A first-time reader cannot tell from the label whether grammar is currently open or closed.
   Where: https://dpdict.net/ (right column on every results page)
   Screenshots: `web-agent-testers/runs/nadia/008.png`, `web-agent-testers/runs/nadia/041.png`. Certain: yes, visible on screen.

8. **Cryptic home page and long search placeholder — nadia, arjun, tom.**
   No plain "what DPD is / it is free" sentence near the search box; the licence (CC BY-NC-SA 4.0) appears only in small print. Unexplained jargon: "CST", "Velthuis", "niggahīta", "kita", "i > e". The placeholder is a full sentence ("Search for Pāḷi or English words above using Unicode or Velthuis characters."), and tapping "?" opens a narrow tooltip that covers the home-page instructions it sits on. Footer version string "v0.4.20261026" reads like a build date.
   Where: https://dpdict.net/
   Screenshots: `web-agent-testers/runs/nadia/039.png`, `web-agent-testers/runs/tom/022.png`, `web-agent-testers/runs/arjun/001.png`. Certain: yes for what is on screen.

9. **Example sentences are Pāḷi only, no English translation visible — nadia.**
   Under "examples" for metta 1, sentences are shown with citations (MN31, MN62) but no translation alongside.
   Where: https://dpdict.net/?tab=dpd&q=metta#metta_1
   Screenshot: `web-agent-testers/runs/nadia/048.png`. Certain: yes for the visible examples; an English reader may not know translations live in the "Tipiṭaka Translations" tab.

10. **Weak focus indication on the search box — arjun (measured).**
    Focus change around the search box measured at most 1.6:1, below the 2:1 of a clearly visible focus ring.
    Where: https://dpdict.net/
    Screenshot: `web-agent-testers/runs/arjun/001.png`. Certain: yes, measured.

11. **Tapping a search suggestion gives no immediate feedback — tom.**
    Suggestions appear as plain text; tapping the first "metta" left only a spinner in the search button until results appeared on the next look.
    Where: https://dpdict.net/?tab=dpd&q=metta
    Screenshots: `web-agent-testers/runs/tom/003.png`, `web-agent-testers/runs/tom/004.png`. Certain about what happened; may be expected async loading.

12. **One slow home-page load on restart (transient) — nadia.**
    One `wat start` timed out after 30s navigating to /, an immediate retry loaded normally.
    Where: https://dpdict.net/
    Screenshot: none recorded. Certain: observed once; may not reproduce.

### Flagged but not confirmed as a bug
- The "dpd logo" link was flagged as having no name on every screen; measuring it gave the name "dpd logo", so this is recorded as a passing `expect name` check, not a bug (tom `009.png`, nadia `055.png`, arjun `001.png`).

## What works well

The search box is focused on arrival, typing offers live suggestions immediately, and homonyms are separated with meanings in the summary list ("metta 1 adj.", "metta 2 nt. … goodwill; friendliness; kindness"). Reading an entry works end to end: grammar expands to lemma/IPA/construction/root, examples show sourced sentences, declension shows the full paradigm, and searching an inflected form ("mettā") lands on the right entry with a form-by-form mapping. Entry text contrast measured 17.35:1 (WCAG AA pass). No tester submitted the feedback form.

## Tests (replay with no model)

- `web-agent-testers/tests/nadia-search-and-read-entry.spec.ts` — home → search "metta" → open "metta 1" → grammar → examples → declension. Known bugs: "DPD" tab 41×18px, "?" button 20.8×20.8px.
- `web-agent-testers/tests/nadia-inflected-form-lookup.spec.ts` — search "mettā" → open "mettā" entry. No known bugs recorded.
- `web-agent-testers/tests/tom-lookup-metta.spec.ts` — type "metta" → tap suggestion → open "metta 2" entry. Known bugs: grammar pill 66×21px, "?" button 20.8px.
- `web-agent-testers/tests/tom-find-contact-docs.spec.ts` — envelope (Email updates form tab, closed unsubmitted) → docs tab → "?". Known bug: "?" button size.
- `web-agent-testers/tests/tom-open-feedback.spec.ts` — search "metta" → "metta 2" → feedback pill → reads the panel only, stops before any form. No known bugs recorded.
- `web-agent-testers/tests/arjun-search-metta.spec.ts` — search "metta" → open "metta 1". Known bugs: ambiguous duplicate results, 21px sub-links, "?" 20.8px.
- `web-agent-testers/tests/arjun-search-metta-inflected.spec.ts` — search "mettā" → open "mettā" entry. Known bug: metta entries still ranked first.

Replay: `npm install -D @playwright/test && npx playwright install`, then `BASE_URL=https://dpdict.net npx playwright test web-agent-testers/tests`.
