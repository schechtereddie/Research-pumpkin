from __future__ import annotations

import unittest

from render import render_markdown


class RenderMarkdownTests(unittest.TestCase):
    def test_includes_source_citations_and_warning(self):
        report = render_markdown(
            "quantum error correction",
            {"summary": "A concise overview.", "url": "https://example.org/wiki"},
            [],
            [],
            [],
            ["arXiv lookup failed: timed out"],
        )

        self.assertIn("# Research Brief: quantum error correction", report)
        self.assertIn("https://example.org/wiki", report)
        self.assertIn("## Source availability", report)
        self.assertIn("arXiv lookup failed: timed out", report)

    def test_reports_empty_results(self):
        report = render_markdown("a novel topic", None, [], [], [])
        self.assertIn("## No results", report)

    def test_formats_long_author_list(self):
        authors = [f"Author {i}" for i in range(9)]
        report = render_markdown(
            "topic",
            None,
            [{"title": "Paper", "authors": authors}],
            [],
            [],
        )
        self.assertIn("Author 7 et al.", report)


if __name__ == "__main__":
    unittest.main()
