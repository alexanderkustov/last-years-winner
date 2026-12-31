import json, re, unittest, tempfile
from pathlib import Path
from unittest.mock import patch
import fetch_prices as fp

ROOT=Path(__file__).resolve().parents[1]
FRIENDS=json.loads((ROOT/"data/friends.json").read_text())

class FriendsRecs(unittest.TestCase):
    def test_separate_manifest(self):
        original=json.loads((ROOT/"data/strategies.json").read_text())
        self.assertEqual([p["ticker"] for p in FRIENDS["picks"]], ["APH","NVT","ETN","LAES","QUBT","QBTS","APLD"])
        self.assertEqual([s["id"] for s in original["strategies"]],["winner","champions","silver","monkey"])
        for field in ("entry_date","end_date","start_usd","benchmark"):
            self.assertEqual(FRIENDS[field],original[field])
        self.assertEqual(fp.friends_tickers(),["APH","NVT","ETN","LAES","QUBT","QBTS","APLD"])
        self.assertFalse(set(fp.friends_tickers()) & set(fp.extra_tickers()))
        page=(ROOT/"index.html").read_text()
        embedded=re.search(r'<script id="friends-config" type="application/json">(.*?)</script>',page).group(1)
        self.assertEqual(json.loads(embedded),FRIENDS)
        self.assertEqual(re.findall(r'data-friend="([A-Z]+)"',page),fp.friends_tickers()+["SPY"])
        self.assertEqual(re.findall(r'data-friend-series="([A-Z]+)"',page),fp.friends_tickers())
        self.assertEqual(re.findall(r'data-opinion="([A-Z]+)"',page),fp.friends_tickers())
        for pick in FRIENDS["picks"]:
            opinion=pick["opinion"]
            self.assertEqual(opinion["as_of"],"2026-12-30")
            self.assertTrue(opinion["summary"] and opinion["bull"] and opinion["risk"])
            self.assertTrue(all(s["url"].startswith("https://") for s in opinion["sources"]))

    def test_fetch_new_tickers_after_tournament(self):
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/"prices.json";calls=[]
            def fetch(t):
                calls.append(t)
                if t=="NVT":raise ValueError("Missing quote")
                return {"2026-12-27":2,"2026-12-31":10}
            out.write_text(json.dumps({"NVT":{"2026-12-29":100}}))
            with patch.object(fp,"OUT",out),patch.object(fp,"fetch",side_effect=fetch),patch.object(fp.time,"sleep"):
                fp.main()
            expected = fp.CORE_TICKERS + fp.extra_tickers() + fp.friends_tickers() + fp.ai_tickers()
            self.assertEqual(calls, list(dict.fromkeys(expected)))
            prices=json.loads(out.read_text())
            self.assertIn("BRK-B", prices)
            self.assertEqual(prices["APH"],{"2026-12-31":10})
            self.assertEqual(prices["ETN"],{"2026-12-31":10})
            self.assertEqual(prices["NVT"],{"2026-12-29":100})
            for t in fp.CORE_TICKERS+fp.extra_tickers():self.assertIn("2026-12-31",prices[t])

if __name__=="__main__":unittest.main()
