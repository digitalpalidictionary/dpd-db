"""The web app states its own facts: crawler files and the front page head."""

import json
import re

import pytest
from fastapi.testclient import TestClient

from exporter.webapp.main import app
from exporter.webapp.site_facts import DESCRIPTION, JSON_LD, LLMS_TXT

client = TestClient(app)

ONE_DAY = "public, max-age=86400"


def test_robots_txt() -> None:
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert response.text == "User-agent: *\nAllow: /\n"
    assert response.headers["cache-control"] == ONE_DAY
    assert client.head("/robots.txt").status_code == 200


def test_llms_txt() -> None:
    response = client.get("/llms.txt")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert response.text == LLMS_TXT
    assert response.headers["cache-control"] == ONE_DAY
    assert client.head("/llms.txt").status_code == 200


def test_front_page_head_states_the_facts() -> None:
    html = client.get("/").text
    for tag in (
        f'<meta name="description" content="{DESCRIPTION}" />',
        '<meta property="og:type" content="website" />',
        '<meta property="og:site_name" content="Digital Pāḷi Dictionary" />',
        '<meta property="og:title" content="Digital Pāḷi Dictionary" />',
        f'<meta property="og:description" content="{DESCRIPTION}" />',
        '<meta property="og:url" content="https://www.dpdict.net/" />',
        '<link rel="canonical" href="https://www.dpdict.net/" />',
    ):
        assert tag in html, tag
    blocks = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL
    )
    assert len(blocks) == 1
    assert json.loads(blocks[0]) == JSON_LD


@pytest.mark.parametrize("path", ["/?q=gacchati", "/?tab=bd", "/?utm_source=x", "/bd"])
def test_other_views_do_not_claim_to_be_the_front_page(path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert 'rel="canonical"' not in response.text
    assert "og:url" not in response.text
    assert f'content="{DESCRIPTION}"' in response.text
