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
