#!/usr/bin/env python3
"""Fetch daily adjusted closes for the experiment tickers from Yahoo Finance
and append them to data/prices.json. No API key needed."""
import json, urllib.request, urllib.error, urllib.parse, os, datetime, math, re, time
from pathlib import Path
from zoneinfo import ZoneInfo

CORE_TICKERS = ["MRNA", "SPY"]
BASE = Path(__file__).resolve().parent
OUT = BASE / "data" / "prices.json"
CONFIG = BASE / "data" / "strategies.json"
FRIENDS_CONFIG = BASE / "data" / "friends.json"

def extra_tickers():
    config = json.loads(CONFIG.read_text())
    symbols = {h["ticker"] for s in config["strategies"] for h in s["holdings"]}
    if config["benchmark"] != "SPY" or not all(re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{0,9}", t) for t in symbols):
        raise ValueError("Invalid strategy manifest")
    return sorted(symbols.difference(CORE_TICKERS))


def friends_tickers():
    config = json.loads(FRIENDS_CONFIG.read_text())
    symbols = [p["ticker"] for p in config["picks"]]
    if (config["benchmark"] != "SPY" or config["entry_date"] != "2026-12-31"
            or len(symbols) != len(set(symbols))
            or not all(re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{0,9}", t) for t in symbols)):
        raise ValueError("Invalid friends manifest")
    return symbols


def ai_tickers():
    teams = json.loads((BASE / "data" / "ai-picks.json").read_text())
    return list(dict.fromkeys(h["ticker"] for team in teams for h in team["holdings"]))


def fetch(ticker):
    encoded = urllib.parse.quote(ticker, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{encoded}?range=2y&interval=1d&events=div,splits"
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
    # Preserve the original experiment's error behavior. A problem with an
    # additional contestant must not prevent the original core from updating.
    for t in CORE_TICKERS:
        prices.setdefault(t, {}).update(fetch(t))
        print(t, "latest:", max(prices[t]), prices[t][max(prices[t])])
    for t in dict.fromkeys(extra_tickers() + friends_tickers() + ai_tickers()):
        try:
            time.sleep(0.35)
            observed = {d: v for d, v in fetch(t).items() if d >= "2026-12-28"}
            if not observed:
                raise ValueError("No prices since selection date")
            prices.setdefault(t, {}).update(observed)
            print(t, "latest:", max(prices[t]), prices[t][max(prices[t])])
        except urllib.error.HTTPError as exc:
            print(f"::warning::{t} price refresh failed (HTTP {exc.code}); retaining prior data")
            # Respect provider throttling. Try again on the next scheduled run.
            if exc.code == 429:
                break
        except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            print(f"::warning::{t} price refresh failed ({type(exc).__name__}); retaining prior data")
    with open(OUT, "w") as f:
        json.dump(prices, f, indent=1, sort_keys=True)

if __name__ == "__main__":
    main()

