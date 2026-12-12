# Portfolio analysis

Load for allocation, optimization, rebalance, correlation and attribution requests.

## Route
Use existing portfolio optimizer, covariance estimators, risk-parity and attribution engines. Do not create a parallel optimizer in the Skill layer.

## Required inputs
Asset weights or positions, valuation timestamp, return frequency/window, base currency, constraints, risk-free-rate assumption and rebalance horizon. Ask for missing constraints only when they materially affect the output.

## Validation
Report covariance window, estimator, constraints, turnover/cost assumptions and sensitivity to input window. Distinguish optimized weights from executable orders.

## Output
Provide current versus target weights, concentration, risk contribution, expected-return assumptions and warnings. State that allocation output is analytical, not an instruction to trade.
