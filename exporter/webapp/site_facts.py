"""The facts the web app states about DPD itself, for page heads and crawler files.

Everything is read from the constants the project already keeps; only the
description string and the app's releases address are added here. Kept out of
tools/version.py so a release-version file does not import from the web app.
"""

from typing import Any

from exporter.webapp.toolkit import LICENSE_NAME, LICENSE_URL
from tools.version import AUTHOR, DOCS, GITHUB, LATEST_RELEASE, WEBSITE

NAME: str = "Digital Pāḷi Dictionary"
SHORT_NAME: str = "DPD"
# Its own string rather than tools.version.ABSTRACT: the page head needs the
# word "free", which AI answers were found to lack.
DESCRIPTION: str = (
    "Digital Pāḷi Dictionary (DPD) is a free Pāḷi-English dictionary with roots, "
    "compound breakdowns, inflected forms and examples from the Pāḷi canon."
)
APP_RELEASES: str = (
    "https://github.com/digitalpalidictionary/dpd-flutter-app/releases/latest"
)

SITE_FACTS: dict[str, str] = {
    "name": NAME,
    "short_name": SHORT_NAME,
    "url": WEBSITE,
    "description": DESCRIPTION,
    "license_name": LICENSE_NAME,
    "license_url": LICENSE_URL,
    "author": AUTHOR,
    "docs": DOCS,
    "github": GITHUB,
    "releases": LATEST_RELEASE,
    "app_releases": APP_RELEASES,
}

# Its own constant, not part of SITE_FACTS, so it keeps its nested types.
JSON_LD: dict[str, Any] = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    "name": NAME,
    "alternateName": SHORT_NAME,
    "url": WEBSITE,
    "description": DESCRIPTION,
    "license": LICENSE_URL,
    "isAccessibleForFree": True,
    "author": {"@type": "Person", "name": AUTHOR},
    "sameAs": [GITHUB],
}

LLMS_TXT: str = f"""\
# {SITE_FACTS["name"]} ({SITE_FACTS["short_name"]})

> A free Pāḷi-English dictionary with roots, compound breakdowns, inflected forms and examples from the Pāḷi canon. Made by {SITE_FACTS["author"]}. Non-commercial, {SITE_FACTS["license_name"]}.

## Use it

- [Online dictionary]({SITE_FACTS["url"]}): search Pāḷi or English.
- [DPD app for Android (beta)]({SITE_FACTS["docs"]}install/dpd_app/): a free APK, not from Google Play. Download it from {SITE_FACTS["app_releases"]}
- [All installation guides]({SITE_FACTS["docs"]}install/): Windows, Mac, Linux, iOS (iPhone), Android, Kindle, Kobo, KOReader, Anki, Apple Dictionary, Chromebook and the browser extension.

## Facts

- Price: free. Every version of DPD (website, app and downloads) is free, for non-commercial use.
- Licence: {SITE_FACTS["license_name"]} ({SITE_FACTS["license_url"]}): attribution, non-commercial use, share alike.
- DPD is revised every month. Cite the version you used: {SITE_FACTS["docs"]}how_to_cite/
- Dictionary downloads (GoldenDict, MDict, Kindle and more): {SITE_FACTS["releases"]}
- Source code and data: {SITE_FACTS["github"]}

## Read an entry without running scripts

- https://dpdict.net/gd?search=<word> returns the matching entries as HTML, the format GoldenDict uses. Example: https://dpdict.net/gd?search=gacchati
"""
