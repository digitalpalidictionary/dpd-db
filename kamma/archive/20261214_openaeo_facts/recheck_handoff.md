# Recheck handoff — full check, one month after #303 (run in January 2027)

How this brief reaches you: a systemd user timer (`dpd-openaeo-recheck.timer`,
2027-01-14 09:00 local, persistent) launches an `omp -p` agent in the repo
root with this file as its brief. If you are that agent, work through the job
below. If you are another agent (OpenBot or similar) the owner pasted this
into, same brief.

## Why you are reading this

Commit `92eaa0c9` (#303, "state dpd facts for ai tools") made DPD's own pages
state its basic facts: page head on the web app (description, Open Graph,
JSON-LD, canonical on the bare front page only), `/robots.txt` and `/llms.txt`
on the web app, and the help-site build (site_url, description, author,
robots.txt, sitemap without build dates, DPD-app links on the home page). The
thread was implemented, reviewed (PASSED), finalized and archived at
`kamma/archive/20261214_openaeo_facts/` — read its `spec.md`, `plan.md` and
`review.md` first.

Phase 4 of the plan (live checks) was left partly open **on purpose**:

- The web-app server (dpdict.net) was NOT updated when the code shipped. The
  owner said the server update happens next month. On 2026-12-14 dpdict.net
  still served the old build (the new routes answered 404).
- github.io was verified done on 2026-12-14; results are recorded in the
  archived `plan.md` under 4.2.
- docs.dpdict.net was still the old build on 2026-12-14. Its nightly 01:00 UTC
  git pull copies from the github.io repo and is independent of the dpdict
  server update, so it may have caught up on its own — verify, don't assume.

## Your job

1. **Confirm the deployment state first** (read-only curl):
   - `https://www.dpdict.net/robots.txt` and `/llms.txt` answer 200
     `text/plain` → the server was updated. If still 404, the update has not
     happened: report that to the owner, do the parts that do not depend on
     it, and say so plainly.
   - `https://docs.dpdict.net/license/` holds
     `<link rel="canonical" href="https://digitalpalidictionary.github.io/license/">`
     → the nightly pull ran.
2. **Run the full Phase 4 live checks** from the archived `plan.md` — 4.1,
   4.2 on **both hosts** (the github.io results from 2026-12-14 are already
   recorded there; skip only what plan.md records as done), including the
   browser checks — and record every result with the date:
   web-app robots/llms GET+HEAD 200 `text/plain` with the one-day
   cache header; home page holds description, the Open Graph tags, `og:url`
   and canonical, and a JSON-LD block; `/?q=gacchati` holds neither canonical
   nor `og:url`; the footer version matches GitHub's `releases/latest` tag.
   Browser check on docs.dpdict.net: Home → Pāḷi Resources through the menu →
   tick a device → the list filters → back lands on Home.
3. **The month-later measurement (4.3, recorded, not a gate):**
   a. Run one OpenAEO free scan of `dpdict.net` (openaeo.dev, paste the
      domain, "Run it on mine"). December before-state: **47/100** (4 of 49
      checks passed, 22 failed, 22 not measured).
   b. Put the same questions to one AI model, stateless (one fresh chat per
      question), and record one line per answer: does it say DPD is free, does
      it state the licence name including NonCommercial (CC BY-NC-SA 4.0), and
      does it mention the DPD Android app when asked about installing on
      Android?
      December before-state: licence — 1 of 2 answers dropped NonCommercial
      (said CC BY-SA 4.0); Android install — 3 of 3 never mentioned the DPD
      Android app (one called GoldenDict's full version a paid app);
      recommendation — 2 of 2 already named DPD first with a correct
      description of its grammar features. The gap was facts about DPD, not
      whether it is named.
      The December prompts were not recorded verbatim — only the answers and
      their grouping. Recreate prompts for the three intents, in the same
      shape: licence ×2 ("what licence does the Digital Pāḷi Dictionary use?"
      and "is it OK to reuse DPD data in my app?"), Android install ×3 ("best
      Pāḷi dictionary app for Android?", "how do I install a Pāḷi dictionary
      on Android?", "is there a free Pāḷi dictionary app for Android?"),
      recommendation ×2 ("which dictionary should I use for reading suttas in
      Pāḷi?", "compare Pāḷi dictionary options for sutta study").
      For reference, the December answers were logged starting "PROMPT 1 …
      PROMPT 3" in session `01a271f6` (archived; project epitaka, 2026-12-14).
   c. Paste the score and a one-line result per question into the archived
      `plan.md` under 4.3, with the date.
4. **Report to the owner.** Record only in the repo files. Do not write to
   GitHub issue #303 unless the owner asks; closing it is the owner's call.

## Rules

- Read `kamma/workflow.md` and the archived thread files before working.
- No git writes and no commits unless the owner asks; the owner commits.
- Never touch `config.ini` or `.env`; leave `gui2/data/*` alone (other
  sessions edit them).
- If anything is broken, report it; do not fix silently.
