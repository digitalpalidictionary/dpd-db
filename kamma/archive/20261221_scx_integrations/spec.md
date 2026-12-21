# Spec: add SuttaCentral Express and SuttaCentral Now

**Thread:** 20261221_scx_integrations · **GitHub issue:** none given

## Requests

> R1: "check out the very latest email in my gmail called Re: SCX and add thoe two the docs"
>
> R2: "and also the links within webapp, goldendict and the android app, and epitaka as well."

## Source

Email "Re: SCX" from Sāmaṇera Saṅkhato, 2026-12-21. It holds two filled-in
`add_your_app` files (one for suttacentral.now, one for suttacentral.express) and
`scx_pics.zip` (main, lookup and turn-on pictures, light and dark). Read from the mailbox.
The attachments sit in the scratchpad, not in the repo.

## What it should do

- **R1, two docs pages**, in the style of `docs/integrations/epitaka.md` (short, plain, no hype):
  - `docs/integrations/sutta_central_express.md`
  - `docs/integrations/sutta_central_now.md`
- `mkdocs.yaml` nav: two entries between "Sutamaya" and "Sutta Central Website"
  ("Sutta Central Express", then "Sutta Central Now").
- `README.md` Integrations list: two lines after "Sutta Central" and before "Sutta Central
  Voice" (alphabetical).
- `newsletter/useful_links.md`: Express in the Apps list (it has native apps), Now in the
  Websites list, both with a Docs link.
- Pictures from the email go in `docs/pics/sutta_central_express/` on the Express page.
- **R2, the sutta links.** The sutta info section shows "Websites using Sutta Central".
  - SC Express is already there in all four places. Nothing to add for it.
  - SC Now is missing. Add a row "SC Now" after "SC Express" in the db model, the webapp
    template, the GoldenDict template, the Android app and ePitaka.
  - Link pattern `https://suttacentral.now/{sc_code lower}/en/sujato`. The email says the
    URLs match suttacentral.net, and gives `https://suttacentral.now/mn1/en/sujato`.
  - `docs/features/sutta_info.md` table gets the matching row.

## Verified facts used on the pages (all from the maker's two files)

- Both: made by "sankhato", free, no ads, accounts or in-app purchases, source CC0 at
  `sr.ht/~benmneb`, with mirrors on Codeberg and GitHub. The site is a frontend for
  SuttaCentral.net. Same URLs: change `.net` to `.now` or `.express`.
- Both: DPD word lookup on Pāḷi, using the DPD data SuttaCentral ships. Meanings, grammar,
  construction, inflections, deconstructor splits. Full entries at `/define/word`.
- **Now:** web only (plus the SuttaCentral Redirect browser extension). Works with
  JavaScript off. All SuttaCentral languages, live from the SuttaCentral API. About 112 KB
  for a first sutta visit.
- **Express:** English translations only. Apps for Windows (.exe), macOS (.dmg), Linux
  (.AppImage), Android 7+ (.apk), a Kiwix ZIM and a site archive, all from the release
  page, none in a store. They work fully offline and do not update themselves. The site is
  rebuilt on the 1st of each month. v1.9.0, November 2026.
- Turn on lookup: Text settings (eye icon), tick Root text, tick Word lookup (key D).
- Express install details, all from its file: Windows "protected your PC" step, Mac
  "Open Anyway" step, Android arm64 APK (armv7 for old 32-bit), "Install unknown apps", Play
  Protect step, about 1 GB free while installing, checksums and a PGP signature in the
  release notes, a new APK installs over the old one and keeps your place, rebuilt on the
  1st of each month and with each release.
- Now details, all from its file: text-only site at txt.suttacentral.now, a "Use offline"
  page, SuttaCentral Redirect extension (Chrome and Firefox store links), lookup works on
  the Latin script only, "Apply" button with JavaScript off, other-language dictionaries
  with English DPD fallback (Spanish, Chinese, Portuguese, Indonesian, Dutch). The Express
  file says nothing about the Latin-script limit.

## Assumptions and uncertainties

- "those two" is read as two pages, one per site. The maker said we may combine them. We
  keep two, since the sutta links name them separately.
- The pictures are named `scx_*` and come with the Express files. They show the same
  interface for both. They are used on the Express page only, so the Now page claims no
  picture of its own.
- I have not opened either site. Link checks (200 status) run during the work. Figures
  such as "112 KB" are the maker's own claims and are worded as the maker's.
- The email does not say whether the `.now` link pattern works for every sutta. Spot-check a
  few codes: a DN, an SN with a hyphen-free code, a Khuddaka code.
- `docs/pali_resources.md` also lists apps. Not asked, so not touched.
- The pages go to the maker to check before they go live, as the template says. Sending
  that mail is the user's decision, not part of this thread.

## Constraints

- No git command that changes anything. No commit. No GitHub writes.
- Android app and ePitaka are separate repos: edit the files, leave them uncommitted.
- Every sentence on a public page comes from the facts above. No money talk.
- Lint and type check every Python file touched.

## How we will know it is done

- The docs build shows both pages and the nav order.
- All links on both pages return 200.
- The SC Now row appears in the webapp and GoldenDict output for a sutta word, and the
  tests for both templates pass.
- The Android and ePitaka code analyse clean, and the new getter gives the right URL.
