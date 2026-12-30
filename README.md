# Last Year's Winner

A public, pre-registered paper-portfolio experiment inspired by buying the S&P 500's best-performing stock of the previous year. No real trades.

- **Historical comparison (supplied, not independently audited)** — the viral claim ($10k since 2015 → $5.14M) reportedly recomputed from
  dividend-adjusted prices: **$4.03M**, vs $43,753 for SPY (to 28 Dec 2026).
- **2027 experiment** — $10,000 paper portfolios in Moderna (selected using the supplied
  year-to-date rankings before the final close) vs SPY, entering at the 31 Dec 2026 close, held through 2027.
  Daily adjusted prices are refreshed by GitHub Actions. Prior adjusted prices may be
  restated by the provider (e.g. dividends); changes are visible in Git history.
  The exact entry date is 2026-12-31, never a later substitute. The fixed ticker
  selection is not a claim that the final 2026 ranking is known today.

Git history is an auditable record, not immutable: do not rewrite history.
The workflow runs weekdays at 17:30 America/New_York; Pages reads the main branch
price JSON directly because Actions token commits do not trigger a branch Pages rebuild.

Paper portfolio, before tax. Not financial advice.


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

[Friends’ Recs](https://alexanderkustov.github.io/last-years-winner/#friends) tracks Amphenol (APH), nVent (NVT), Eaton (ETN), SEALSQ (LAES), Quantum Computing Inc. (QUBT), D-Wave Quantum (QBTS) and Applied Digital (APLD) as seven independent $10,000 paper positions, against $10,000 in SPY. These are user-supplied picks, not an additional ranked strategy or a change to the registered tournament. Same exact 31 December 2026 adjusted-close entry and 2027 end date; report common observation dates among entered positions, cumulative values, total returns and excess return versus SPY in percentage points. A missing exact entry quote remains pending and does not suppress the other entered positions. No real trades. The daily updater fetches the new symbols after the registered tournament symbols, so a missing Friends quote cannot block the tournament's comparison. See [the separate manifest](data/friends.json), including dated research notes with primary source links. Run `python render_friends.py` after updating the manifest. The seven picks are not independent diversifiers; the newest four are reported-loss-making speculative businesses. Research notes are hypotheses, not investment advice.

## Historical comparison (2000–28 December 2026)

Recomputed from the public [point-in-time S&P 500 price and membership dataset](https://github.com/Johnbrick123/sp500-data/releases/tag/data), using release assets updated 30 December 2026 with SHA-256 digests recorded in [the audit](data/backtest.json). The audit includes all 27 annual selections, eligible universe sizes, stocks lacking rank endpoints, constituent holding returns, verified acquisition exits and cumulative values. No original price records are republished.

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

Reproduce with Python and pandas/pyarrow: download the five named assets from the release above and run `python backtest.py --source /path/to/assets --out data/backtest.json`. The release tag is mutable, so the script verifies the original digests and refuses a silently changed snapshot. The derived audit is frozen here for checking the arithmetic independently of future release revisions. For the shorter period run `python backtest.py --source /path/to/assets --start-year 2015 --out data/backtest-2015.json`, then `python render_history.py` to update the embedded chart and static tables. Run `python -m unittest discover -s tests`.

### Optional Bitcoin comparison

The historical charts share an optional **BTC/USD** overlay (off by default). Enabling BTC switches to the 2015 window, since it did not exist in 2000. Selecting 2000 hides BTC again. This is a separate, continuous $10,000 buy-and-hold benchmark, not an extra 2027 contestant. Buy at the daily UTC close on 2 January 2015 for Next close, or 31 December 2014 for Same close, and sample the same annual end dates as the stock backtests through 28 December 2026. Bitcoin trades continuously; its UTC daily closes do not coincide exactly with US equity closes, and it has no annual cash gaps. Drawdown is calculated from all daily BTC closes, including weekends. Fees and taxes excluded.

Source: [Yahoo Finance BTC-USD historical prices](https://finance.yahoo.com/quote/BTC-USD/history/). The frozen derived values and endpoint prices are in [data/btc-benchmark.json](data/btc-benchmark.json), including the fingerprint of the underlying filtered daily price series. Reproduce with `python btc_benchmark.py`; source revisions may change results. The live paper portfolios and price updater are unchanged.
