"""Research tools that look things up instead of making them up.

Both sources are free and need no key: Hacker News search and GitHub search.
Every tool says what it searched and what it found. Finding nothing is reported
as finding nothing, never filled in.
"""
import html
import re

import requests

HN = "https://hn.algolia.com/api/v1/search"
GITHUB = "https://api.github.com/search/repositories"
HEADERS = {"User-Agent": "vc-firm-demo"}


def _get(url: str, params: dict) -> dict:
    r = requests.get(url, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return r.json()


def _plain(text: str, limit: int = 220) -> str:
    text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text or "")).split())
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "..."


def competitors(category: str) -> str:
    """Products launched on Hacker News in this category."""
    try:
        d = _get(HN, dict(query=category, tags="show_hn", hitsPerPage=6, typoTolerance="false", queryType="prefixNone"))
    except requests.RequestException as e:
        return f"SEARCH FAILED for '{category}' ({type(e).__name__}). Report competition as not checked."
    if not d["hits"]:
        return f"No 'Show HN' launches found for '{category}'. This is one source only, so it does not prove there is no competition."
    rows = [f"- {h['title']} ({h['created_at'][:4]}, {h.get('points') or 0} points) https://news.ycombinator.com/item?id={h['objectID']}"
            for h in d["hits"]]
    return f"{d['nbHits']} 'Show HN' launches match '{category}'. Closest matches:\n" + "\n".join(rows)


def technology(terms: str) -> str:
    """Public code for each claimed technology, and for all of them together."""
    parts = [t.strip() for t in terms.split(",") if t.strip()][:4]
    if not parts:
        return "No technology terms given. Report technology as not checked."
    queries = [(p, f'"{p}" in:name,description,topics') for p in parts]
    if len(parts) > 1:
        queries.append(("all of them together", " ".join(f'"{p}"' for p in parts) + " in:name,description,topics"))
    out = []
    for label, q in queries:
        try:
            d = _get(GITHUB, dict(q=q, sort="stars", per_page=1))
        except requests.RequestException as e:
            out.append(f"- {label}: SEARCH FAILED ({type(e).__name__}), not checked")
            continue
        top = d["items"][0] if d["items"] else None
        out.append(f"- {label}: {d['total_count']} public GitHub projects"
                   + (f", largest is {top['full_name']} ({top['stargazers_count']} stars)" if top else ""))
    return "Public code found:\n" + "\n".join(out) + "\nMany projects means the technology exists, not that this startup has built it."


def public_mentions(company: str) -> str:
    """What people on Hacker News have said about the company by name."""
    try:
        d = _get(HN, dict(query=f'"{company}"', tags="comment", hitsPerPage=5, typoTolerance="false", queryType="prefixNone"))
    except requests.RequestException as e:
        return f"SEARCH FAILED for '{company}' ({type(e).__name__}). Report public opinion as not checked."
    hits = [h for h in d["hits"] if company.lower() in _plain(h.get("comment_text"), 10**6).lower()]
    if not hits:
        return f"No Hacker News comments mention '{company}'. Report public opinion as unknown, not as negative."
    rows = [f"- {h['created_at'][:10]}: \"{_plain(h['comment_text'])}\"" for h in hits]
    return f"{d['nbHits']} comments match '{company}'. Some may be about a different company with the same name:\n" + "\n".join(rows)
