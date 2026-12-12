# Market research

Load this reference for market overview, price, OHLCV, ticker, order book, funding, liquidation and market-data quality questions.

## Route
- Price/ticker/OHLCV: existing market-data handlers and CCXT/data adapters.
- Order book/liquidity: orderbook handler plus `OrderValidator` only for analytical checks; missing depth remains unverified.
- Funding/liquidation: corresponding market handlers; state venue and timestamp.
- Market overview: combine only the requested indicators; do not automatically call every data source.

## Required inputs
Ask for asset/symbol and venue when ambiguity changes the result. Ask for interval and time range for historical analysis. If the user asks for current market state, retrieve fresh data rather than relying on prior messages.

## Output
Summarize last observation, change/metric, source, timestamp, data tier, freshness and quality warnings. Keep raw candles/orderbook levels in artifacts unless a small sample is essential.
