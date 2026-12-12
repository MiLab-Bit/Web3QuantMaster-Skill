# Risk assessment

Load for VaR/CVaR, GARCH, stress testing, exposure, leverage, liquidation and liquidity questions.

## Route
Use existing risk engines and `src/engines/trade_safety.py`. Never manually approximate risk metrics if an engine exists.

## Required inputs
Portfolio positions and valuation timestamp, quote currency, leverage/margin assumptions, return window, confidence level and horizon. For liquidity analysis, require current orderbook evidence and disclose its timestamp.

## Validation
Identify method (historical/parametric/GARCH), confidence and horizon. Check finite inputs, missing observations, concentration, leverage, liquidity and scenario coverage. Do not infer liquidation price without the required margin and exchange rules.

## Output
Separate measured risk from scenario estimates. State limitations and unverified inputs. Unknown liquidity or stale prices must remain explicit warnings.
