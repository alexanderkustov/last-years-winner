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
