"""Tests for app/helpers.py.

Run from the project folder with: python -m unittest discover tests
"""

import json
import sys
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parents[1] / "app"))
# only used for fetching abstracts, which these tests don't do
sys.modules.setdefault("requests_html", Mock())

import helpers  # noqa: E402

MATCH = {
    "id": "1706.03762",
    "score": 0.9,
    "metadata": {
        "title": "Attention Is All You Need",
        "authors": "Ashish Vaswani, Noam Shazeer",
        "abstract": "We propose a new network architecture.",
        "year": 2017,
        "month": "Jun",
    },
}


def search(citation_counts: dict[str, int] | None) -> dict[str, Any]:
    index = Mock()
    index.query.return_value = {"matches": [MATCH]}
    with patch("helpers.get_citation_counts", return_value=citation_counts):
        return json.loads(helpers.get_matches(index, 100, vector=[0.1]))


class GetMatchesTest(unittest.TestCase):
    def test_includes_citation_counts(self) -> None:
        result = search({"1706.03762": 100})
        self.assertEqual(result["papers"][0]["citation_count"], 100)
        self.assertNotIn("citation_error", result)

    def test_warns_when_citation_counts_are_unavailable(self) -> None:
        result = search(None)
        self.assertIn("citation_error", result)
        self.assertIsNone(result["papers"][0]["citation_count"])

    def test_no_warning_when_papers_have_no_counts(self) -> None:
        self.assertNotIn("citation_error", search({}))


if __name__ == "__main__":
    unittest.main()
