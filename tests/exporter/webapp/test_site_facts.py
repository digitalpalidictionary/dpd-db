"""The facts DPD publishes about itself reach machine readers intact."""

from exporter.webapp.site_facts import DESCRIPTION, JSON_LD, LLMS_TXT

CC_URL = "https://creativecommons.org/licenses/by-nc-sa/4.0/"


def test_llms_txt_is_a_single_titled_document() -> None:
    lines = LLMS_TXT.splitlines()
    assert lines[0] == "# Digital Pāḷi Dictionary (DPD)"
    assert sum(line.startswith("# ") for line in lines) == 1
    assert LLMS_TXT.endswith("\n") and not LLMS_TXT.endswith("\n\n")


def test_llms_txt_states_every_fact() -> None:
    for fact in (
        "CC BY-NC-SA 4.0",
        CC_URL,
        "Bodhirasa Bhikkhu",
        "https://digitalpalidictionary.github.io/install/dpd_app/",
        "https://digitalpalidictionary.github.io/install/",
        "https://digitalpalidictionary.github.io/how_to_cite/",
        "https://github.com/digitalpalidictionary/dpd-flutter-app/releases/latest",
        "https://github.com/digitalpalidictionary/dpd-db/releases",
        "not from Google Play",
        "iOS (iPhone)",
        "https://dpdict.net/gd?search=gacchati",
    ):
        assert fact in LLMS_TXT, fact


def test_llms_txt_has_no_unfilled_placeholder_or_ipad() -> None:
    assert "iPad" not in LLMS_TXT
    assert "{" not in LLMS_TXT
    assert "}" not in LLMS_TXT


def test_json_ld_states_the_facts() -> None:
    assert JSON_LD["@type"] == "WebSite"
    assert JSON_LD["url"] == "https://www.dpdict.net/"
    assert JSON_LD["license"] == CC_URL
    assert JSON_LD["isAccessibleForFree"] is True
    assert JSON_LD["author"]["name"] == "Bodhirasa Bhikkhu"
    assert "https://github.com/digitalpalidictionary/dpd-db" in JSON_LD["sameAs"]
    assert JSON_LD["description"] == DESCRIPTION
