from __future__ import annotations

import unittest
from unittest.mock import patch

import research_sources


class ResearchSourceTests(unittest.TestCase):
    @patch("research_sources._get_json")
    def test_wikipedia_returns_summary_and_canonical_link(self, get_json):
        get_json.return_value = {
            "title": "Quantum error correction",
            "extract": "A summary.",
            "content_urls": {"desktop": {"page": "https://example.org/wiki"}},
        }

        result = research_sources.fetch_wikipedia("quantum error correction")

        self.assertEqual(result["summary"], "A summary.")
        self.assertEqual(result["url"], "https://example.org/wiki")

    @patch("research_sources._get_json")
    def test_openalex_prefers_a_real_landing_page(self, get_json):
        get_json.return_value = {
            "results": [
                {
                    "title": "A paper",
                    "primary_location": {
                        "landing_page_url": "https://example.org/paper",
                        "source": {"host_organization_name": "Not a URL"},
                    },
                    "authorships": [{"author": None}],
                }
            ]
        }

        result = research_sources.fetch_openalex("topic")

        self.assertEqual(result[0]["url"], "https://example.org/paper")

    @patch("research_sources._get_text", return_value="<feed/>")
    @patch("research_sources.feedparser.parse")
    def test_arxiv_uses_https_and_encoded_query_parameters(self, parse, get_text):
        parse.return_value.entries = []

        research_sources.fetch_arxiv("quantum error correction", limit=6)

        url = get_text.call_args.args[0]
        params = get_text.call_args.kwargs["params"]
        self.assertEqual(url, "https://export.arxiv.org/api/query")
        self.assertEqual(params["search_query"], "all:quantum error correction")
        self.assertEqual(params["max_results"], 6)


if __name__ == "__main__":
    unittest.main()
