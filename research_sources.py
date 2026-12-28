from typing import Any

import feedparser
import requests

USER_AGENT = "ResearchBriefGenerator/1.0 (https://github.com/schechtereddie/Research-pumpkin)"

def _get_json(url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    r = requests.get(url, params=params or {}, headers={"User-Agent": USER_AGENT}, timeout=20)
    r.raise_for_status()
    return r.json()


def _get_text(url: str, params: dict[str, Any] | None = None) -> str:
    r = requests.get(url, params=params or {}, headers={"User-Agent": USER_AGENT}, timeout=20)
    r.raise_for_status()
    return r.text


def fetch_wikipedia(topic: str) -> dict[str, Any] | None:
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(topic, safe='')}"
    data = _get_json(url)
    if "extract" not in data:
        return None
    content_urls = data.get("content_urls") or {}
    desktop = content_urls.get("desktop") or {}
    return {
        "title": data.get("title", topic),
        "url": desktop.get("page"),
        "summary": data.get("extract"),
        "last_updated": data.get("timestamp"),
    }


def fetch_arxiv(topic: str, limit: int = 8) -> list[dict[str, Any]]:
    params = {
        "search_query": f"all:{topic}",
        "start": 0,
        "max_results": limit,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    payload = _get_text("https://export.arxiv.org/api/query", params=params)
    feed = feedparser.parse(payload)
    items = []
    for e in feed.entries:
        items.append({
            "title": e.get("title", "").strip(),
            "authors": [a.name for a in e.get("authors", [])],
            "summary": e.get("summary", "").strip(),
            "link": e.get("link"),
            "published": e.get("published")
        })
    return items


def fetch_openalex(topic: str, limit: int = 8) -> list[dict[str, Any]]:
    url = "https://api.openalex.org/works"
    params = {
        "search": topic,
        "per_page": limit,
        "sort": "publication_year:desc,cited_by_count:desc"
    }
    data = _get_json(url, params=params)
    out = []
    for w in data.get("results", []):
        title = w.get("title")
        year = w.get("publication_year")
        cited = w.get("cited_by_count")
        doi = (w.get("doi") or "").removeprefix("https://doi.org/")
        authors = [
            author["display_name"]
            for authorship in w.get("authorships", [])
            if (author := authorship.get("author")) and author.get("display_name")
        ]
        venue = (w.get("host_venue") or {}).get("display_name")
        location = w.get("primary_location") or {}
        open_access = w.get("open_access") or {}
        best_url = (
            location.get("landing_page_url")
            or open_access.get("oa_url")
            or w.get("doi_url")
            or (("https://doi.org/" + doi) if doi else None)
        )
        out.append({
            "title": title,
            "authors": authors,
            "venue": venue,
            "year": year,
            "cited_by_count": cited,
            "url": best_url,
        })
    return out


def fetch_crossref(topic: str, limit: int = 8) -> list[dict[str, Any]]:
    url = "https://api.crossref.org/works"
    params = {"query": topic, "rows": limit, "sort": "published", "order": "desc"}
    data = _get_json(url, params=params)
    items = []
    for it in data.get("message", {}).get("items", []):
        title = (it.get("title") or [""])[0]
        authors = []
        for a in it.get("author", []) or []:
            name = " ".join([x for x in [a.get("given"), a.get("family")] if x])
            if name:
                authors.append(name)
        cont = it.get("container-title", [""])[0]
        year = None
        for fld in ("published-print", "published-online", "issued"):
            if it.get(fld, {}).get("date-parts"):
                year = it[fld]["date-parts"][0][0]
                break
        doi = it.get("DOI")
        url2 = it.get("URL")
        items.append({
            "title": title, "authors": authors, "container": cont,
            "year": year, "doi": doi, "url": url2
        })
    return items