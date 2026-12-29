#!/usr/bin/env python3
"""Fetch daily adjusted closes for the experiment tickers from Yahoo Finance
and append them to data/prices.json. No API key needed."""
import json, urllib.request, os, datetime, math
from zoneinfo import ZoneInfo

TICKERS = ["MRNA", "SPY"]
OUT = os.path.join(os.path.dirname(__file__), "data", "prices.json")

def fetch(ticker):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=2y&interval=1d&events=div,splits"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    result = data["chart"]["result"][0]
    ts = result["timestamp"]
    adj = result["indicators"]["adjclose"][0]["adjclose"]
    # Exclude the current session until after the normal US market close.
    # Weekday scheduling is after 17:30; manual runs must also avoid intraday rows.
    now = datetime.datetime.now(ZoneInfo("America/New_York"))
    prices = {}
    for t, a in zip(ts, adj):
        d = datetime.datetime.fromtimestamp(t, ZoneInfo("America/New_York")).date()
        if d > now.date() or (d == now.date() and now.hour < 17):
            continue
        if a is not None and math.isfinite(a) and a > 0:
            prices[d.isoformat()] = round(a, 4)
    if not prices:
        raise ValueError(f"No valid completed prices for {ticker}")
    return prices

def main():
    prices = {}
    if os.path.exists(OUT):
        with open(OUT) as f:
            prices = json.load(f)
    for t in TICKERS:
        prices.setdefault(t, {}).update(fetch(t))
        print(t, "latest:", max(prices[t]), prices[t][max(prices[t])])
    with open(OUT, "w") as f:
        json.dump(prices, f, indent=1, sort_keys=True)

if __name__ == "__main__":
    main()
