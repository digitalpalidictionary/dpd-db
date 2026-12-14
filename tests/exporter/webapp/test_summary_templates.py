"""Each result row has one link for screen readers and the Tab key."""

import re
from pathlib import Path

TEMPLATES = sorted(Path("exporter/webapp/templates").glob("*_summary.html"))
ARROW_LINK = re.compile(r"<a\b[^>]*>►</a>")


def test_all_summary_templates_are_found() -> None:
    assert len(TEMPLATES) == 12


def test_arrow_link_is_hidden_from_assistive_tech_and_tab_key() -> None:
    for template in TEMPLATES:
        links = ARROW_LINK.findall(template.read_text(encoding="utf-8"))
        assert len(links) == 1, template.name
        assert 'aria-hidden="true"' in links[0], template.name
        assert 'tabindex="-1"' in links[0], template.name
