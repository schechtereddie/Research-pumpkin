from __future__ import annotations

import unittest
from contextlib import redirect_stderr
from io import StringIO

import requests

from app import _fetch_source


class FetchSourceTests(unittest.TestCase):
    def test_request_failure_is_reported_for_partial_results(self):
        warnings: list[str] = []
        stderr = StringIO()

        def unavailable_source():
            raise requests.Timeout("provider timed out")

        with redirect_stderr(stderr):
            result = _fetch_source("OpenAlex", unavailable_source, warnings)

        self.assertIsNone(result)
        self.assertEqual(warnings, ["OpenAlex lookup failed: provider timed out"])
        self.assertIn("Warning:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
