# Sutta Central Now

[SuttaCentral Now](https://suttacentral.now){target="_blank"} is a fast, minimal alternative frontend for [SuttaCentral.net](https://suttacentral.net){target="_blank"}. It shows the whole SuttaCentral library as light web pages, with DPD word lookup on the Pāḷi. The lookup works even with JavaScript turned off.

It is made by sankhato, is free, and has no ads or accounts. The source code is open and given to the public domain under CC0.

## Sutta Central Now contains

- the whole SuttaCentral library: the root texts, every available translation, and the guides, essays and other site pages
- DPD word lookup on the Pāḷi texts
- full dictionary pages for any word, for example [suttacentral.now/define/dhamma](https://suttacentral.now/define/dhamma){target="_blank"}
- a text-only version for text browsers, at [txt.suttacentral.now](https://txt.suttacentral.now){target="_blank"}

The web address works like SuttaCentral.net. Change `.net` to `.now` in any SuttaCentral link and the same page opens. For example, `https://suttacentral.net/mn1/pli/ms` becomes `https://suttacentral.now/mn1/pli/ms`.

To open suttacentral.net links on suttacentral.now automatically, install the SuttaCentral Redirect extension for [Chrome](https://chromewebstore.google.com/detail/suttacentral-redirect/noaddajdfegpjfgpmbhcbahofgkceaan){target="_blank"} or [Firefox](https://addons.mozilla.org/firefox/addon/suttacentral-redirect/){target="_blank"}.

## Install

Nothing to install. Open [suttacentral.now](https://suttacentral.now){target="_blank"} in any browser. Old computers and phones on a weak signal work too, according to the maker. The site needs a connection. Its [Use offline](https://suttacentral.now/offline){target="_blank"} page links to downloads for reading SuttaCentral offline.

It is a website, so every visit gets the latest version.

## Looking up a word

To use DPD, open a sutta, for example [MN 1](https://suttacentral.now/mn1/en/sujato){target="_blank"}.

- Click the eye icon, **Text settings**, in the bar at the top right of the page (at the bottom on mobile).
- Tick **Root text** (or press **V**) to show the Pāḷi. On a Pāḷi-only page such as [MN 1 in Pāḷi](https://suttacentral.now/mn1/pli/ms){target="_blank"}, skip this step.
- Tick **Word lookup** (or press **D**).
- With JavaScript turned off, use the tick boxes and press **Apply**.

Click any Pāḷi word. With JavaScript, a panel opens with its DPD entries. The arrows step to the previous or next word. Without JavaScript, the entries show in a panel at the bottom of the page.

Each entry shows the meaning, the part of speech and the construction. The book icon opens the full dictionary page for the word.

If the word is an inflected form, DPD's inflection table finds its headwords. If it is a compound or sandhi, DPD's deconstructor splits it. Lookup works on the Latin script only.

## Which DPD

In English, the lookup uses the DPD data that SuttaCentral ships, taken from SuttaCentral's GitHub repository. DPD is named in the panel's help, with a link to the DPD website.

For Spanish, Chinese, Portuguese, Indonesian and Dutch, the lookup uses SuttaCentral's own dictionaries in those languages. It falls back to English DPD for words they lack.

## Related

[SuttaCentral Express](sutta_central_express.md) is the same frontend by the same maker, with English translations only and apps that work offline.

## Help

- Contact and bug reports: feedback@suttacentral.now
- [Issue tracker](https://todo.sr.ht/~benmneb/suttacentral-ssr){target="_blank"}
- [Source code](https://sr.ht/~benmneb/suttacentral-ssr){target="_blank"}
