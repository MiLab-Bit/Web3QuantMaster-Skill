# Safety and data provenance

## Product boundary

Web3QuantMaster is a read-only research and analysis system. It must not:
- submit, sign, route, or execute live orders;
- move, custody, or approve assets;
- produce personalized buy/sell/long/short instructions;
- represent a backtest or paper simulation as live execution.

## Evidence semantics

Every external-data result should preserve, where available:
- provider/source;
- observed_at and fetched_at in UTC;
- requested and actual time range;
- chain, exchange, market, symbol and interval identifiers;
- freshness/staleness;
- data tier: live, cache, estimated, offline;
- missing intervals and quality flags;
- transformations, assumptions and warnings.

Never label cache, estimate, or offline fallback as live data. If a critical field is unknown, report unknown. Do not infer safety from missing evidence.

## Market depth and slippage

- Missing orderbook: slippage is unverified, not safe.
- Empty, malformed, non-finite, crossed, or insufficient depth: reject the estimate or mark it unavailable.
- Never replace missing depth with a favorable default.
- Preserve the existing fail-closed behavior in `src/engines/trade_safety.py`.

## Research integrity

- Backtest results require the data range, venue, fees, slippage, funding assumptions, and strategy parameters.
- Distinguish in-sample, out-of-sample, and walk-forward evidence.
- Flag survivorship bias, look-ahead bias, overfitting, multiple-testing risk, and insufficient sample size when relevant.
- Factor analysis should report sample window, frequency, IC method, missing-value treatment, and significance limitations.
- Risk metrics must identify confidence level, horizon, return series, and method.
- Portfolio results must identify constraints, covariance window, rebalance assumptions, and concentration limits.

## Secret handling

Never place credentials in workflow manifests, logs, examples, result artifacts, or model-visible output. Resolve credentials from environment/config providers. Redact secret-like fields before serialization.
