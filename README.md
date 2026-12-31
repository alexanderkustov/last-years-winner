# Last Year's Winner

What happens if you buy last year’s best-performing S&P 500 stock and hold it for a year? This public experiment tracks four pre-registered $10,000 paper portfolios against SPY through 2027. Explore the portfolios, a separate set of friends’ picks, and historical results going back to 2000 on the [live dashboard](https://alexanderkustov.github.io/last-years-winner/).

The original portfolio holds Moderna (MRNA), selected from the supplied year-to-date rankings before the final 2026 close. The registered entry for all four portfolios is the 31 December 2026 adjusted close. All positions are simulated and returns are before tax.

## Run locally

From the repository root, serve the checked-in dashboard with Python 3 (the price workflow uses Python 3.12). The site has no build step.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local dashboard](http://127.0.0.1:8000/). Even in a local preview, the page requests the price file from GitHub’s main branch first and falls back to the served copy of `data/prices.json`. Historical charts and tables are embedded in `index.html`.

Run the offline checks from the same directory. They use the Python standard library and the checked-in data.

```sh
python3 -m unittest discover -s tests
```

The [price workflow](.github/workflows/update-prices.yml) runs `fetch_prices.py` on weekdays at 17:30 America/New_York and commits changes to `data/prices.json`. Adjusted closes can change when the provider restates prices. Git history records those revisions. Reading the main-branch file lets Pages display them between site rebuilds.

## Side-by-side 2027 experiment (registered 29 December 2026)

Separate tabs compare four fixed paper portfolios against SPY on the same entry and end dates.
New selections are frozen before entry: the [28 December ranking](https://redstonemarkets.com/learn/best-performing-sp-500-stocks-ytd) was cross-checked against [TickerTerminal](https://tickerterminal.com/lists/best-performing-sp500-stocks-2026). That is a pre-year-end ranking, not the final annual league table.

| Contestant | Initial allocation |
|---|---|
| Last Year's Winner (original) | MRNA 100% |
| Champions League | MRNA, SNDK, DELL, PANW, OKTA, 20% each |
| Silver Medal | SNDK 100% |
| Monkey | PLD, KMB, HUBB, KMI, HUM, 20% each |
| Benchmark | SPY 100% |

The Monkey universe is derived from the [500-company open dataset snapshot at commit 328d403](https://github.com/datasets/s-and-p-500-companies/blob/328d40321202751ccb1ebdd5b906eb0830959b4f/data/constituents.csv), dated 26 December. Use the alphabetical first ticker per CIK. Credit: datasets/s-and-p-500-companies contributors and Wikipedia List of S&P 500 companies; the ticker-only derived universe is attributed under CC BY-SA 4.0. The pre-existing original experiment commit SHA is the seed; hash seed + ":" + ticker with SHA-256, sort ascending, take five. The universe and seed are stored in Git, with no redraws. [Machine-readable rules](data/strategies.json). Run `python3 -m unittest discover -s tests` to reproduce the selections and check updater safeguards.

All new portfolios buy and hold initial fractional allocations, without rebalancing, fees, tax or leverage. Adjusted price ratios approximate total returns; providers may restate historical adjusted prices. Missing exact entry prices or quotes are never substituted, and the leaderboard uses a common observation date for every strategy and SPY. No inferred daily prices; drawdown is measured on observed complete dates. The original MRNA/SPY registration remains unchanged. The existing GitHub Actions updater fetches all prices, and GitHub Pages renders them; no backend or paid service.


## Friends’ Recs (added 30 December 2026)

[Friends’ Recs](https://alexanderkustov.github.io/last-years-winner/#friends) tracks Amphenol (APH), nVent (NVT), Eaton (ETN), SEALSQ (LAES), Quantum Computing Inc. (QUBT), D-Wave Quantum (QBTS) and Applied Digital (APLD) as seven independent $10,000 paper positions, against $10,000 in SPY. These are user-supplied picks, not an additional ranked strategy or a change to the registered tournament. Same exact 31 December 2026 adjusted-close entry and 2027 end date; report common observation dates among entered positions, cumulative values, total returns and excess return versus SPY in percentage points. A missing exact entry quote remains pending and does not suppress the other entered positions. No real trades. The daily updater fetches the new symbols after the registered tournament symbols, so a missing Friends quote cannot block the tournament's comparison. See [the separate manifest](data/friends.json), including dated research notes with primary source links. Run `python3 render_friends.py` after updating the manifest. The seven picks are not independent diversifiers; the newest four are reported-loss-making speculative businesses. Research notes are hypotheses, not investment advice.

## Historical comparison (2000–28 December 2026)

The original viral claim of $5.14M from $10,000 since 2015 came with a supplied dividend-adjusted comparison of $4.03M versus $43,753 for SPY through 28 December 2026. Those figures were not independently audited. The table below reports the repository’s own reconstruction.

The backtest uses the public [point-in-time S&P 500 price and membership dataset](https://github.com/Johnbrick123/sp500-data/releases/tag/data), using release assets updated 30 December 2026 with SHA-256 digests recorded in [the audit](data/backtest.json). The audit includes all 27 annual selections, eligible universe sizes, stocks lacking rank endpoints, constituent holding returns, verified acquisition exits and cumulative values. No original price records are republished.

- Default **next close**: rank at the preceding year's final trading close; enter on the new year's first trading-day close and exit at its final close (December 28 for incomplete 2026). Each portfolio starts at $10,000 in 2000. The 2015 toggle starts a separate $10,000 portfolio, with the original 2015–2026 selections and returns preserved. SPY uses the same exposure convention; cash in the annual gap.
- **Same close**: a clearly marked hypothetical sensitivity entering at the close which supplies the ranking. Useful to compare to the original supplied figures, but not executable after observing that close.
- Rank stocks using adjusted closes over the entire preceding year; exclude candidates without both tradable endpoints. Use the membership in force on the ranking date, not today's names. Source labels preserve delisted securities and may normalize renames. Known duplicate share classes reduced to the alphabetically first label.
- Monkey: SHA-256 of original pre-registration commit + colon + holding year + colon + historical security label; five lowest hashes from the contemporaneous tradable universe. No future-price filter or redraws.
- Confirmed acquisition exits: Time Warner (2001), Burlington Resources (2006), UST (2009), El Paso (2012), old Allergan (2015), Cablevision (2016), Spectra Energy (2017), Maxim (2021), Juniper (2025). Sell at the last tradable close, hold cash through year-end; this is an approximation rather than tracking the merger consideration. No synthetic stock prices. Portfolio drawdown is measured on observed daily values; source halt marks may understate untradeable losses.

Default next-close results (all values in USD, rounded):

| Strategy | Since 2000 | Max daily drawdown | Since 2015 |
|---|---:|---:|---:|
| Winner | $159,764 | 97.5% | $3,596,502 |
| Champions | $180,854 | 86.0% | $337,423 |
| Silver | $275,621 | 85.9% | $133,276 |
| Monkey | $138,870 | 69.4% | $41,759 |
| SPY | $73,351 | 56.1% | $44,136 |

The same strategy that looks spectacular from 2015 lost most of its initial capital after the dot-com crash; the winner portfolio was worth just $329 at the end of 2011. The random selection is one frozen seeded path, not an expected-return estimate. The source reconstructs historical membership and prices, and selection excludes unavailable endpoint prices, so this is not a complete independent CRSP-quality audit. Same-close results differ. This reconstructed, retrospectively selected sample is not an independently audited investment result. 2026 is partial. The fixed forward test is unchanged.

Reproduce with Python and pandas/pyarrow: download `prices.parquet`, `membership_intervals.parquet`, `no_trade_days.csv`, `exit_gaps.csv` and `recycled_tickers.csv` from the release above into one directory and run `python3 backtest.py --source /path/to/assets --out data/backtest.json`. The release tag is mutable, so the script verifies the original digests and refuses a silently changed snapshot. The derived audit is frozen here for checking the arithmetic independently of future release revisions. For the shorter period run `python3 backtest.py --source /path/to/assets --start-year 2015 --out data/backtest-2015.json`, then `python3 render_history.py` to update the embedded chart and static tables. Run `python3 -m unittest discover -s tests`.

### Optional Bitcoin comparison

The historical charts share an optional **BTC/USD** overlay (off by default). Enabling BTC switches to the 2015 window, since it did not exist in 2000. Selecting 2000 hides BTC again. This is a separate, continuous $10,000 buy-and-hold benchmark, not an extra 2027 contestant. Buy at the daily UTC close on 2 January 2015 for Next close, or 31 December 2014 for Same close, and sample the same annual end dates as the stock backtests through 28 December 2026. Bitcoin trades continuously; its UTC daily closes do not coincide exactly with US equity closes, and it has no annual cash gaps. Drawdown is calculated from all daily BTC closes, including weekends. Fees and taxes excluded.

Source: [Yahoo Finance BTC-USD historical prices](https://finance.yahoo.com/quote/BTC-USD/history/). The frozen derived values and endpoint prices are in [data/btc-benchmark.json](data/btc-benchmark.json), including the fingerprint of the underlying filtered daily price series. Reproduce with `python3 btc_benchmark.py`; source revisions may change results. The live paper portfolios and price updater are unchanged.
