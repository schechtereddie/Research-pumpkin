#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path
from collections.abc import Callable
from typing import Any

import requests

from research_sources import fetch_wikipedia, fetch_arxiv, fetch_openalex, fetch_crossref
from render import render_markdown


def _fetch_source(
    name: str,
    fetch: Callable[[], Any],
    warnings: list[str],
) -> Any:
    try:
        return fetch()
    except requests.RequestException as exc:
        warning = f"{name} lookup failed: {exc}"
        warnings.append(warning)
        print(f"Warning: {warning}", file=sys.stderr)
        return None


def main():
    parser = argparse.ArgumentParser(description="Lightweight research gatherer that outputs a Markdown report.")
    parser.add_argument("topic", help="Research topic (quoted if spaced)")
    parser.add_argument("--limit", type=int, default=8, help="Max items per paper source (1–50)")
    parser.add_argument("--outfile", default="report.md", help="Output Markdown file")
    args = parser.parse_args()

    topic = args.topic.strip()
    if not topic:
        parser.error("topic must not be empty")
    if not 1 <= args.limit <= 50:
        parser.error("--limit must be between 1 and 50")

    print(f"🔎 Researching: {topic!r}")

    warnings: list[str] = []
    wiki = _fetch_source("Wikipedia", lambda: fetch_wikipedia(topic), warnings)
    arxiv = _fetch_source("arXiv", lambda: fetch_arxiv(topic, limit=args.limit), warnings)
    openalex = _fetch_source("OpenAlex", lambda: fetch_openalex(topic, limit=args.limit), warnings)
    crossref = _fetch_source("Crossref", lambda: fetch_crossref(topic, limit=args.limit), warnings)

    report = render_markdown(topic, wiki, arxiv, openalex, crossref, warnings)
    Path(args.outfile).write_text(report, encoding="utf-8")

    print(f"✅ Wrote {args.outfile}")
    if warnings:
        print(f"⚠️  {len(warnings)} source(s) failed; see Source availability in the report.")
    print("Tip: Open it in the Markdown preview (Ctrl/Cmd+Shift+V).")

if __name__ == "__main__":
    main()