#!/usr/bin/env python3
"""Build the optional historic BTC/USD benchmark from Yahoo daily closes."""
import argparse, datetime as dt, hashlib, json, math, urllib.request
from pathlib import Path
BASE = Path(__file__).resolve().parent
SOURCE = "https://finance.yahoo.com/quote/BTC-USD/history/"
def build(history, payload):
    result = payload["chart"]["result"][0]
    if result["meta"]["symbol"] != "BTC-USD" or result["meta"]["currency"] != "USD":
        raise ValueError("Wrong instrument/currency")
    periods = history["periods"]
    first, end = periods[0]["signal"], history["end_date"]
    timestamps, closes = result["timestamp"], result["indicators"]["quote"][0]["close"]
    if len(timestamps) != len(closes):
        raise ValueError("Prices/timestamps differ in length")
    prices = {}
    for stamp, value in zip(timestamps, closes):
        date = dt.datetime.fromtimestamp(stamp, dt.timezone.utc).date().isoformat()
        if first <= date <= end:
            if date in prices or value is None or not math.isfinite(value) or value <= 0:
                raise ValueError("Duplicate or invalid close: " + date)
            prices[date] = value
    expected = [(dt.date.fromisoformat(first) + dt.timedelta(days=i)).isoformat()
                for i in range((dt.date.fromisoformat(end)-dt.date.fromisoformat(first)).days+1)]
    if sorted(prices) != expected:
        raise ValueError("Missing daily BTC closes")
    modes = {}
    for mode, entry in (("next_close", periods[0]["entry"]), ("same_close", first)):
        start_price = prices[entry]
        quantity = history["start_usd"] / start_price
        peak, dd = start_price, 0
        for date in expected:
            if date < entry:
                continue
            peak = max(peak, prices[date])
            dd = max(dd, 1 - prices[date]/peak)
        modes[mode] = {"entry_date": entry, "entry_close": start_price,
                       "value": round(quantity*prices[end],2),
                       "max_drawdown_pct": round(dd*100,6),
                       "annual": [{"year": p["year"], "date":p["end"],
                                   "close": prices[p["end"]],
                                   "value": round(quantity*prices[p["end"]],2)}
                                  for p in periods]}
    return {"ticker":"BTC-USD","source":SOURCE,
            "method":"Continuous fractional BTC buy-and-hold from matching initial entry date to stock backtest cutoff; USD daily UTC closes, not synchronized US equity closing times. No fees or taxes. Drawdown from all daily closes, including weekends.",
            "start_usd":history["start_usd"],"end_date":end,
            "daily_close_sha256":hashlib.sha256(json.dumps(prices,sort_keys=True,separators=(",",":")).encode()).hexdigest(),
            "modes":modes}
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--history",type=Path,default=BASE/"data/backtest-2015.json")
    parser.add_argument("--input",type=Path,help="Optional saved Yahoo chart response")
    parser.add_argument("--out",type=Path,default=BASE/"data/btc-benchmark.json")
    args=parser.parse_args()
    history=json.loads(args.history.read_text())
    if args.input:
        payload=json.loads(args.input.read_text())
    else:
        start=dt.datetime.fromisoformat(history["periods"][0]["signal"]).replace(tzinfo=dt.timezone.utc)
        until=dt.datetime.fromisoformat(history["end_date"]).replace(tzinfo=dt.timezone.utc)+dt.timedelta(days=1)
        url=f"https://query1.finance.yahoo.com/v8/finance/chart/BTC-USD?period1={int(start.timestamp())}&period2={int(until.timestamp())}&interval=1d"
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=30) as response:
            payload=json.load(response)
    data=build(history,payload)
    args.out.write_text(json.dumps(data,indent=2)+"\n")
    print({k:(v["value"],v["max_drawdown_pct"]) for k,v in data["modes"].items()})
if __name__ == "__main__":
    main()
