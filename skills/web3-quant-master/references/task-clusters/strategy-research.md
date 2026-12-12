# Strategy research

Load for strategy diagnosis, backtests, parameter optimization and walk-forward validation.

## Route
Use the registered strategy and backtest engines. Reuse the existing engine registry; do not implement a second backtester in the Skill layer.

## Required inputs
Symbol/market, venue, timeframe, date range, strategy identifier and parameters. State fee, slippage, funding, position sizing, leverage and stop assumptions. If an assumption is not supplied, use only a documented engine default and disclose it.

## Validation
Separate in-sample from out-of-sample results. For optimized parameters, require an untouched validation window or walk-forward evidence. Flag too few trades, unstable regimes, high turnover, drawdown concentration and multiple-testing risk.

## Output
Include total/annualized return where supported, max drawdown, Sharpe/Sortino, trade count, win rate, profit factor, exposure, costs, benchmark and evaluation window. Omit unavailable metrics rather than fabricating them.
