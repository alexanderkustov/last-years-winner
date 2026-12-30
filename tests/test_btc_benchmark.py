import json, re, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class BitcoinBenchmark(unittest.TestCase):
    def test_frozen_values(self):
        btc=json.loads((ROOT/"data/btc-benchmark.json").read_text())
        history=json.loads((ROOT/"data/backtest-2015.json").read_text())
        self.assertEqual(btc["end_date"],history["end_date"])
        for mode in ("next_close","same_close"):
            a=btc["modes"][mode]
            self.assertEqual(a["entry_date"],history["periods"][0]["entry" if mode=="next_close" else "signal"])
            self.assertEqual([r["date"] for r in a["annual"]],[p["end"] for p in history["periods"]])
            for r in a["annual"]:
                self.assertAlmostEqual(r["value"],btc["start_usd"]*r["close"]/a["entry_close"],places=2)
            self.assertEqual(a["value"],a["annual"][-1]["value"])
            self.assertGreater(a["max_drawdown_pct"],0)
            self.assertLess(a["max_drawdown_pct"],100)
    def test_embedded_config(self):
        page=(ROOT/"index.html").read_text()
        embedded=re.search(r'<script id="btc-config" type="application/json">(.*?)</script>',page).group(1)
        self.assertEqual(json.loads(embedded),json.loads((ROOT/"data/btc-benchmark.json").read_text()))
        self.assertEqual(len(re.findall(r'data-btc-toggle aria-pressed="false"',page)),4)
        self.assertEqual(page.count("data-btc-summary hidden"),4)
