import hashlib,json,unittest,sys,tempfile
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
import fetch_prices as fp
ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT/"data/strategies.json").read_text())
class TestRules(unittest.TestCase):
 def test_manifest(self):
  self.assertEqual([s["id"] for s in CONFIG["strategies"]],["winner","champions","silver","monkey"])
  for s in CONFIG["strategies"]:
   self.assertAlmostEqual(sum(h["weight"] for h in s["holdings"]),1)
   self.assertEqual(len({h["ticker"] for h in s["holdings"]}),len(s["holdings"]))
  self.assertEqual(CONFIG["entry_date"],"2026-12-31")
  self.assertEqual(CONFIG["end_date"],"2027-12-31")
  self.assertEqual(CONFIG["strategies"][0]["holdings"][0]["ticker"],"MRNA")
 def test_frozen_draw(self):
  raw=(ROOT/"data/monkey-universe.txt").read_bytes()
  self.assertEqual(hashlib.sha256(raw).hexdigest(),CONFIG["monkey"]["universe_sha256"])
  symbols=raw.decode().splitlines()
  self.assertEqual(len(set(symbols)),500)
  seed=CONFIG["monkey"]["seed"]
  result=sorted(symbols,key=lambda s:(hashlib.sha256((seed+":"+s).encode()).hexdigest(),s))[:5]
  self.assertEqual(result,[h["ticker"] for h in CONFIG["strategies"][3]["holdings"]])
 def test_ranked_picks(self):
  ranks=[h["ticker"] for h in CONFIG["ranking"]["top_five"]]
  self.assertEqual(ranks,[h["ticker"] for h in CONFIG["strategies"][1]["holdings"]])
  self.assertEqual(ranks[1],CONFIG["strategies"][2]["holdings"][0]["ticker"])
 def test_ui_manifest_matches(self):
  import re
  raw=(ROOT/"index.html").read_text()
  embedded=re.search(r'<script id="experiment-config" type="application/json">(.*?)</script>',raw).group(1)
  self.assertEqual(json.loads(embedded),CONFIG)
 def test_core_kept_on_throttle(self):
  with tempfile.TemporaryDirectory() as tmp:
   out=Path(tmp)/"prices.json";out.write_text(json.dumps({"HUM":{"2026-12-28":100}}))
   def fetch(t):
    if t not in fp.CORE_TICKERS:raise HTTPError("https://example.com",429,"rate limit",{},None)
    return {"2026-12-28":10}
   with patch.object(fp,"OUT",out), patch.object(fp,"fetch",side_effect=fetch),patch.object(fp.time,"sleep"):
    fp.main()
   d=json.loads(out.read_text());self.assertEqual(d["MRNA"],{"2026-12-28":10});self.assertEqual(d["HUM"],{"2026-12-28":100});self.assertIn("SPY",d)
 def test_extra_tickers(self):
  self.assertEqual(set(fp.extra_tickers()),{"SNDK","DELL","PANW","OKTA","PLD","KMB","HUBB","KMI","HUM"})
if __name__=="__main__":unittest.main()
