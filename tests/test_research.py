import pytest
import requests

from vc_firm.grounding import unsupported_numbers, warning
from vc_firm.tools import research


@pytest.fixture
def reply(monkeypatch):
    def use(data):
        def get(url, params):
            if isinstance(data, Exception):
                raise data
            return data(params) if callable(data) else data
        monkeypatch.setattr(research, "_get", get)
    return use


def test_different_startups_get_different_answers(reply):
    reply(lambda p: {"nbHits": 1, "hits": [dict(title=f"Show HN: {p['query']}", created_at="2025-01-01", points=3, objectID="1")]})
    assert research.competitors("cafe booking") != research.competitors("flying cars")


def test_nothing_found_is_not_bad_news(reply):
    reply({"nbHits": 0, "hits": []})
    assert "does not prove" in research.competitors("x")
    assert "unknown, not as negative" in research.public_mentions("x")


def test_failed_search_is_reported(reply):
    reply(requests.ConnectionError())
    for f in (research.competitors, research.technology, research.public_mentions):
        assert "FAILED" in f("x") and "not checked" in f("x")


def test_mentions_must_name_the_company(reply):
    reply({"nbHits": 9, "hits": [dict(created_at="2025-01-01", comment_text="an unrelated comment")]})
    assert "No Hacker News comments" in research.public_mentions("AeroDrive")


def test_only_claimed_technology_is_searched(reply):
    seen = []
    reply(lambda p: seen.append(p["q"]) or {"total_count": 0, "items": []})
    research.technology("maps, payments")
    assert len(seen) == 3 and not any("quantum" in q or "blockchain" in q for q in seen)


def test_number_check_catches_inventions():
    """The invented figures are from a real report written by the first version."""
    pitch = "weWork.in is raising $2M to list cafes for remote work in Bengaluru"
    report = "1. Ask of $2 million. Market of INR 8,150 crores. Sentiment index -0.73. 1.2 million users."
    assert unsupported_numbers(report, [pitch + " 2"]) == ["0.73", "1.2", "8150"]
    assert "do not trust" in warning(report, [pitch + " 2"])
    assert "every figure" in warning("Ask of $2M.", ["raising 2 million"])
