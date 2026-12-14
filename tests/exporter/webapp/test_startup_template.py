"""Render the real landing template without importing the database-backed app."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from jinja2 import Environment, FileSystemLoader, select_autoescape

from exporter.webapp.site_facts import JSON_LD, SITE_FACTS


@pytest.mark.parametrize(
    ("query", "results", "welcome"),
    [
        ({}, "", True),
        ({"q": "dhamma"}, "", False),
        ({"q": " "}, "", False),
        ({"tab": "dpd", "q": "dhamma"}, "", False),
        ({"tab": "bd"}, "", False),
        ({"tab": "tt"}, "", False),
        ({}, "<p>Result</p>", False),
    ],
)
def test_welcome_is_present_before_javascript_only_for_empty_dpd_state(
    query: dict[str, str], results: str, welcome: bool
) -> None:
    env = Environment(
        loader=FileSystemLoader("exporter/webapp/templates"),
        autoescape=select_autoescape(),
    )
    output = env.get_template("home.html").render(
        request=SimpleNamespace(query_params=query),
        dpd_results=results,
        book_options=[],
        bd_count=100,
        dpd_release_version="test",
        site=SITE_FACTS,
        site_json_ld=JSON_LD,
    )
    assert ("Search for Pāḷi or English words above" in output) == welcome
    description = f'<p class="message">{SITE_FACTS["description"]}</p>'
    assert (description in output) == welcome
    if results:
        assert "<p>Result</p>" in output


def test_script_built_welcome_shows_the_description_too() -> None:
    # app.js replaces the server-rendered welcome on load, so it needs the line as well
    script = Path("exporter/webapp/static/app.js").read_text(encoding="utf-8")
    assert '<p class="message">${window.DPD_DESCRIPTION}</p>' in script
    template = Path("exporter/webapp/templates/home.html").read_text(encoding="utf-8")
    assert "window.DPD_DESCRIPTION = {{ site.description|tojson }};" in template
