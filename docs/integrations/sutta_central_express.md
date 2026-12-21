# Sutta Central Express

[SuttaCentral Express](https://suttacentral.express){target="_blank"} is a fast, minimal alternative frontend for [SuttaCentral.net](https://suttacentral.net){target="_blank"}. It shows the English translations beside the Pāḷi, with DPD word lookup on the Pāḷi texts. It also comes as apps that work fully offline.

It is made by sankhato, is free, and has no ads, accounts or in-app purchases. The source code is open and given to the public domain under CC0.

![main view](../pics/sutta_central_express/main-view-light.png#only-light)
![main view](../pics/sutta_central_express/main-view-dark.png#only-dark)

## Sutta Central Express contains

- the SuttaCentral library with its English translations
- DPD word lookup on the Pāḷi texts
- full dictionary pages for any word, for example [suttacentral.express/define/dhamma](https://suttacentral.express/define/dhamma){target="_blank"}
- apps for Windows, Mac, Linux and Android that work fully offline

The web address works like SuttaCentral.net. Change `.net` to `.express` in any link to an English sutta and the same page opens. For example, `https://suttacentral.net/mn1/en/sujato` becomes `https://suttacentral.express/mn1/en/sujato`.

## Install

The website needs nothing installed. Open [suttacentral.express](https://suttacentral.express){target="_blank"} in any browser.

The apps are not in any app store. Download the one for your device from the latest release, on [GitHub](https://github.com/benmneb/suttacentral-static/releases/latest){target="_blank"} or [Codeberg](https://codeberg.org/benmneb/suttacentral-static/releases/latest){target="_blank"}.

- **Windows**: run the `.exe`. When it says "Windows protected your PC", click "More info", then "Run anyway".
- **Mac**: open the `.dmg` for your Mac, Apple Silicon or Intel. When it says it cannot be opened because it is from an unidentified developer, go to System Settings, Privacy & Security, click "Open Anyway", then "Open".
- **Linux**: download the `.AppImage` and run it.
- **Android** (7.0 or newer): download the `android_arm64` APK, which suits almost every phone and tablet made since about 2017. If it says "App not installed", use the `android_armv7` APK for older 32-bit devices. Allow your browser or file manager to "Install unknown apps" when asked. If Play Protect warns about an unknown developer, tap "More details", then "Install anyway". It needs about 1 GB of free space while it installs.

The release page also has a Kiwix ZIM file and a site archive. The release notes give checksums and a PGP signature to check the downloads.

## Offline use

The apps, the Kiwix ZIM and the site archive each hold the whole site. Every text, translation, dictionary page, word lookup and search works with no connection. Nothing else needs downloading first.

The website itself needs a connection.

## Updates

The website is rebuilt from SuttaCentral's data on the 1st of each month and with each new release, so every visit gets the latest build.

The apps do not update themselves. Each monthly rebuild publishes new ones, so download the latest from the release page. On Android, a new APK installs over the old one and keeps your place.

## Looking up a word

To use DPD, open a sutta, for example [MN 1](https://suttacentral.express/mn1/en/sujato){target="_blank"}.

- Click the eye icon, **Text settings**, in the bar at the top right of the page (at the bottom on mobile).
- Tick **Root text** (or press **V**) to show the Pāḷi.
- Tick **Word lookup** (or press **D**).

![turn on word lookup](../pics/sutta_central_express/turn-on-light.png#only-light)
![turn on word lookup](../pics/sutta_central_express/turn-on-dark.png#only-dark)

Click any Pāḷi word. A panel opens with its DPD entries: the meaning, the part of speech and the construction. The arrows step to the previous or next word in the text. The book icon opens the full dictionary page for the word.

![looking up a word](../pics/sutta_central_express/lookup-light.png#only-light)
![looking up a word](../pics/sutta_central_express/lookup-dark.png#only-dark)

If the word is an inflected form, DPD's inflection table finds its headwords. If it is a compound or sandhi, DPD's deconstructor splits it.

## Which DPD

The lookup uses the DPD data that SuttaCentral ships, taken from SuttaCentral's GitHub repository. DPD is named in the panel's help, with a link to the DPD website.

## Related

[SuttaCentral Now](sutta_central_now.md) is the same frontend by the same maker, with every SuttaCentral language and no apps.

## Help

- Contact and bug reports: feedback@suttacentral.express
- [Issue tracker](https://todo.sr.ht/~benmneb/suttacentral-static){target="_blank"}
- [Source code](https://sr.ht/~benmneb/suttacentral-static){target="_blank"}
