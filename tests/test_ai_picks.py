import json
import re
import unittest
from pathlib import Path


class AiPicks(unittest.TestCase):
    def test_published_portfolios_match_updater_manifest(self):
        root = Path(__file__).resolve().parents[1]
        teams = json.loads((root / "data/ai-picks.json").read_text())
        page = (root / "index.html").read_text()
        embedded = re.search(r'<script id="ai-config" type="application/json">(.*?)</script>', page)
        self.assertEqual(json.loads(embedded.group(1)), teams)
        self.assertEqual([team["name"] for team in teams],
                         ["Muse", "Grok", "Claude", "ChatGPT", "Antigravity"])
        for team in teams:
            holdings = team["holdings"]
            self.assertEqual(len({h["ticker"] for h in holdings}), 5)
            self.assertEqual([h["weight"] for h in holdings], [0.2] * 5)
            self.assertTrue(all(h["reason"] and "http" not in h["reason"] for h in holdings))
