# Factor research

Load for factor engineering, IC analysis, feature selection and signal quality.

## Route
Use existing indicator, feature-engineering and factor engines. Avoid reimplementing indicators in prose or prompt instructions.

## Required inputs
Asset universe, sampling frequency, observation window, forward-return horizon and target definition. Confirm missing-value and outlier treatment if not fixed by the engine contract.

## Validation
Report IC method (Pearson/Spearman), sample count, stability by time/regime, decay, correlation/redundancy and multiple-testing limitations. Do not equate a high in-sample IC with predictive value.

## Output
Return retained/monitored/retired factors with concise reasons, key statistics, sample window, assumptions and artifact reference for full factor tables.
