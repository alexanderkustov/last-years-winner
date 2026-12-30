#!/usr/bin/env python3
"""Reproduce the historical paper portfolios from the verified release assets.
Requires pandas and pyarrow. No source market data is redistributed.
python backtest.py --source path/to/release-assets --out data/backtest.json
"""
import argparse, hashlib, json, math
from pathlib import Path
import pandas as pd

SEED="90c8c81ecc3bf6f14e67442ba0ac8900970c28fa"
START=10000
CUTOFF="2026-12-28"
SOURCE_URL="https://github.com/Johnbrick123/sp500-data/releases/tag/data"
SOURCE_FILES={
 "prices.parquet":"07581a70b780ba844f1ef0f440c594d1252d6ea1ea32333629c603d9a64923c6",
 "membership_intervals.parquet":"a68fc79922980db6545d2d23e2e2ad8ac90c0a03072efeeb3dcbe1f73349998b",
 "no_trade_days.csv":"b02752ed51a1fa7b19b0f90771e28cc87a9e546da1e87d8fd559d669da383821",
 "exit_gaps.csv":"7fd978df63316793d0b9c7497ba13aa48789f71c02b2db919e884fb0f215364a",
 "recycled_tickers.csv":"58cf35bc54c5c7d93c5ea60039965bc4293cf8fdfb29bedef0b8aac369c16375"
}
# Known multiple share-class labels. Source normalizes renamed tickers.
SHARE_CLASSES=[
 ["GOOG","GOOGL"],["FOX","FOXA"],["FOX-201903","FOXA-201903"],["NWS","NWSA"],
 ["UA","UAA"],["DISCA","DISCK","DISCB"],["CMCSA","CMCSK"],["BRK-A","BRK-B"],
 ["BF-A","BF-B"],["LBTYA","LBTYK"],["LBRDA","LBRDK"]
]
# Confirmed acquisition dates and observed last traded close. Force-liquidation
# convention: sell at that close, keep cash (no proceeds reinvestment).
EXITS={
 (2001,"TWX-200101"):("2001-01-11","2001-01-11","https://www.sec.gov/Archives/edgar/data/1105705/000095014405002361/g93505e10vk.htm"),
 (2006,"BR-200603"):("2006-03-31","2006-03-31","https://www.sec.gov/Archives/edgar/data/1163165/000095012906003485/h34644e8vk.htm"),
 (2009,"UST-200901"):("2009-01-05","2009-01-06","https://www.sec.gov/Archives/edgar/data/764180/000119312509001739/dex991.htm"),
 (2012,"EP-201205"):("2012-05-24","2012-05-25","https://www.sec.gov/Archives/edgar/data/1506307/000119312512253766/d361051dex991.htm"),
 (2015,"AGN-201503"):("2015-03-16","2015-03-17","https://www.sec.gov/Archives/edgar/data/1578845/000119312515096189/d894451dex991.htm"),
 (2016,"CVC-201606"):("2016-06-20","2016-06-21","https://altice.net/documents-ir/altice-completes-acquisition-cablevision-systems-corporation"),
 (2017,"SE-201702"):("2017-02-24","2017-02-27","https://www.sec.gov/Archives/edgar/data/895728/000119312517071994/d356275d6k.htm"),
 (2021,"MXIM"):("2021-08-25","2021-08-26","https://investor.analog.com/news-releases/news-release-details/analog-devices-completes-acquisition-maxim-integrated"),
 (2025,"JNPR"):("2025-07-01","2025-07-02","https://investors.juniper.net/investor-relations/press-releases/press-release-details/2025/Hewlett-Packard-Enterprise-closes-acquisition-of-Juniper-Networks-to-offer-industry-leading-comprehensive-cloud-native-AI-driven-portfolio-2025-vPYowoksZ-/default.aspx")
}
STRATEGIES=["winner","champions","silver","monkey","spy"]

def hash_file(path):
 h=hashlib.sha256()
 with path.open("rb") as f:
  for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
 return h.hexdigest()
def date_text(d):return pd.Timestamp(d).date().isoformat()
def valid(v):return pd.notna(v) and math.isfinite(v) and v>0
def select_random(symbols,year):
 return sorted(symbols,key=lambda t:(hashlib.sha256(f"{SEED}:{year}:{t}".encode()).hexdigest(),t))[:5]

def run(source, start_year=2000):
 for name,expected in SOURCE_FILES.items():
  if hash_file(source/name)!=expected:raise ValueError(f"Asset digest mismatch: {name}; obtain the original snapshot before reproducing.")
 m=pd.read_parquet(source/"membership_intervals.parquet")
 p=pd.read_parquet(source/"prices.parquet",columns=["date","ticker","adj_close"],filters=[
  ("date",">=",pd.Timestamp("1998-12-20")),("date","<=",pd.Timestamp(CUTOFF))])
 if p.duplicated(["date","ticker"]).any():raise ValueError("Duplicate security/date")
 close=p.pivot(index="date",columns="ticker",values="adj_close").sort_index()
 cal=close.SPY.dropna().index
 non=pd.read_csv(source/"no_trade_days.csv",parse_dates=["date"]);nonset=set(zip(non.ticker,non.date))
 recycled=set(pd.read_csv(source/"recycled_tickers.csv").ticker)
 def istrade(t,d):return t in close.columns and valid(close.at[d,t]) and (t,d) not in nonset
 periods=[]; totals={mode:{s:START for s in STRATEGIES} for mode in ["next_close","same_close"]};daily={mode:{s:[START] for s in STRATEGIES} for mode in totals}
 for year in range(start_year,2027):
  prior_start=cal[cal.year==year-2][-1];signal=cal[cal.year==year-1][-1]
  first=cal[cal.year==year][0];end=cal[cal.year==year][-1]
  members=set(m.loc[(m.start<=signal)&(m.end.isna()|(m.end>signal)),"ticker"])
  candidates=members-recycled
  removed_classes=[]
  for group in SHARE_CLASSES:
   matches=sorted(candidates.intersection(group))
   if len(matches)>1:
    candidates.difference_update(matches[1:]);removed_classes+=matches[1:]
  # No information about the holding year is used to make selections.
  universe=sorted(t for t in candidates if istrade(t,signal))
  eligible=[t for t in universe if istrade(t,prior_start)]
  ranks=sorted(((t,float(close.at[signal,t]/close.at[prior_start,t]-1)) for t in eligible),key=lambda x:(-x[1],x[0]))
  if len(ranks)<5 or len(universe)<5:raise ValueError("Incomplete selection")
  winners=[t for t,v in ranks[:5]]
  monkey=select_random(universe,year)
  selections={"winner":winners[:1],"champions":winners,"silver":winners[1:2],"monkey":monkey,"spy":["SPY"]}
  row={"year":year,"signal":date_text(signal),"prior_start":date_text(prior_start),"entry":date_text(first),"end":date_text(end),"partial":year==2026,
       "member_count":len(members),"universe_count":len(universe),"ranked_count":len(eligible),"unranked":[t for t in universe if t not in eligible],
       "unavailable_at_signal":sorted(candidates-set(universe)),"deduplicated_share_classes":sorted(removed_classes),
       "top_five":[{"ticker":t,"prior_return_pct":round(v*100,6)} for t,v in ranks[:5]],"monkey":monkey,"portfolios":{}}
  for sid,tickers in selections.items():
   holdings={}
   for mode,entry in [("next_close",first),("same_close",signal)]:
    dates=cal[(cal>=entry)&(cal<=end)]
    series=[]
    for t in tickers:
     if not istrade(t,entry):raise ValueError(f"Missing executable entry {year}/{t}/{date_text(entry)}")
     # Never silently use a stale terminal quote if end-of-period data are absent.
     if (year,t) in EXITS:
      exit_date,closed,link=EXITS[(year,t)];last=pd.Timestamp(exit_date)
      if not istrade(t,last) or last>=end:raise ValueError(f"Unverified exit {year}/{t}")
     else:
      last=end;closed=None;link=None
      if not istrade(t,last):raise ValueError(f"Missing verified exit {year}/{t}")
     hold=close.loc[dates[dates<=last],t]
     if hold.isna().any() or not (hold>0).all():raise ValueError(f"Unresolved price gap {year}/{t}")
     h=hold/hold.iloc[0]
     if last<end:h=h.reindex(dates).ffill() # verified acquisition exit only
     series.append(h)
     if mode=="next_close":
      holdings[t]={"ticker":t,"entry":date_text(entry),"exit":date_text(last),"return_pct":round(float(h.iloc[-1]-1)*100,6),"valuation_halt_days":sum((t,d) in nonset for d in hold.index)}
      if closed:holdings[t].update({"acquisition_date":closed,"source":link,"exit_rule":"Last tradable close, cash thereafter (no merger consideration reinvestment)."})
     else:holdings[t]["same_close_return_pct"]=round(float(h.iloc[-1]-1)*100,6)
    # Equal-dollar allocation at entry, held without rebalancing within year.
    portfolio=pd.concat(series,axis=1).mean(axis=1)
    initial=totals[mode][sid];values=(portfolio*initial).tolist()
    daily[mode][sid].extend(values)
    totals[mode][sid]=float(values[-1])
    row["portfolios"].setdefault(sid,{"holdings":list(holdings.values())})
    row["portfolios"][sid][mode]={"return_pct":round((float(portfolio.iloc[-1])-1)*100,6),"value":round(totals[mode][sid],2)}
  periods.append(row)
 summary={}
 for sid in STRATEGIES:
  summary[sid]={}
  for mode in totals:
   peak=START;dd=0
   for val in daily[mode][sid]:
    peak=max(peak,val);dd=max(dd,1-val/peak)
   summary[sid][mode]={"value":round(totals[mode][sid],2),"total_return_pct":round((totals[mode][sid]/START-1)*100,6),"max_drawdown_pct":round(dd*100,6)}
 return {"start_usd":START,"start_year":start_year,"end_date":CUTOFF,"source":{"url":SOURCE_URL,"prices_asset_updated_utc":"2026-12-30T03:50:19Z","digests":SOURCE_FILES},"seed":SEED,
  "method":{"universe":"Historical membership [start,end) on prior calendar year's final trading day; known duplicate share classes reduced to alphabetically first label; normalized historical security labels; no current membership filter.",
   "ranking":"Previous calendar-year adjusted-close total return from final trading day two years earlier to signal close. Full endpoint history and tradable prices required; rank descending, ticker tiebreak.",
   "monkey":"Five lowest SHA-256 hashes of original commit SHA + ':' + holding year + ':' + historical security label from tradable prior-year-end membership. No redraws.",
   "next_close":"Signal at prior calendar year-end close; enter first trading day close of new year, exit its last trading day close (2026 ends December 28). Cash between years. Same exposure convention for SPY.",
   "same_close":"Hypothetical prior-year-end entry at the same close used for ranking; not executable without look-ahead at that close. Included as sensitivity and comparison to prior supplied backtest.",
   "price":"Source adjusted prices (split/dividend total return); fractional equal initial holdings, no fees/tax/slippage, no intrayear rebalancing; verified acquired securities exit at last tradable close and hold cash. Halts as marked-to-last-close valuations, not new trades. Max drawdown over observed daily portfolio values. Source reconstructed and independently unaudited here. Securities with missing ranking endpoints excluded; no prices invented."},
  "periods":periods,"summary":summary}
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--source",type=Path,required=True);parser.add_argument("--out",type=Path,required=True);parser.add_argument("--start-year",type=int,choices=[2000,2015],default=2000);args=parser.parse_args()
 result=run(args.source,args.start_year);args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
 for k,v in result["summary"].items():print(k,v)
