import json,unittest,math,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/"data/backtest.json").read_text())
class TestBacktest(unittest.TestCase):
 def test_years_and_selections(self):
  self.assertEqual([p["year"] for p in DATA["periods"]],list(range(2015,2027)))
  for r in DATA["periods"]:
   picks=[x["ticker"] for x in r["top_five"]]
   sels={k:[x["ticker"] for x in p["holdings"]] for k,p in r["portfolios"].items()}
   self.assertEqual(sels["winner"],picks[:1]);self.assertEqual(sels["silver"],picks[1:2]);self.assertEqual(sels["champions"],picks);self.assertEqual(sels["monkey"],r["monkey"])
   self.assertEqual(len(set(sels["monkey"])),5)
   self.assertLess(r["signal"],r["entry"])
 def test_all_annual_math(self):
  for name in DATA["summary"]:
   for mode,field in [("next_close","return_pct"),("same_close","same_close_return_pct")]:
    bal=DATA["start_usd"]
    for row in DATA["periods"]:
     p=row["portfolios"][name];expected=sum(h[field] for h in p["holdings"])/len(p["holdings"])
     self.assertAlmostEqual(expected,p[mode]["return_pct"],places=5)
     bal*=1+p[mode]["return_pct"]/100
     self.assertAlmostEqual(bal,p[mode]["value"],delta=.2)
    self.assertAlmostEqual(bal,DATA["summary"][name][mode]["value"],delta=.2)
 def test_embedded_summary(self):
  page=(ROOT/"index.html").read_text()
  s=json.loads(re.search(r'<script id="historical-config" type="application/json">(.*?)</script>',page).group(1))
  self.assertEqual(s["summary"],DATA["summary"])
  for p,q in zip(s["periods"],DATA["periods"]):
   self.assertEqual(p["year"],q["year"])
   for k,v in p["portfolios"].items():
    for m in ["next_close","same_close"]:self.assertEqual(v[m],q["portfolios"][k][m])
if __name__=="__main__":unittest.main()
