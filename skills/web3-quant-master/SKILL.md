---
name: web3-quant-master
description: Read-only Web3 and crypto quantitative research. Routes market data, strategy backtests, factor research, risk, portfolio, DeFi and on-chain analysis to existing deterministic engines with provenance-aware outputs.
license: MIT
compatibility: Requires the Web3QuantMaster Python project for local engine execution; MCP tools are available when a compatible host is configured.
metadata:
  version: "4.0.0"
  author: "MiLab-Bit"
---

# Web3QuantMaster

Use this Skill to orchestrate quantitative research. Keep the active context limited to the current task.

## Operating contract

- Read-only research only. Never submit, sign, route, or simulate a live exchange order. Do not provide personalized buy/sell instructions.
- Use existing project engines for numerical work. Do not estimate metrics by mental arithmetic when a deterministic engine is available.
- Treat missing, stale, estimated, cached, malformed, or insufficient data as explicitly qualified. Unknown is not safe.
- Never invent market data, chain facts, API availability, backtest results, or test outcomes.
- Never expose API keys, credentials, local secrets, or hidden reasoning in outputs or artifacts.
- Every task must be executable from explicit inputs and external artifacts, not implicit conversation history.

## Minimal workflow

1. Classify the request into one task cluster.
2. Read only the matching reference in `references/task-clusters/`.
3. Load `references/safety-and-provenance.md` when sourcing external data or reporting risk.
4. Ask only for missing inputs that block the requested analysis.
5. Create or resume a workflow manifest using `assets/workflow-manifest.template.json`.
6. Call the narrowest suitable MCP tool or existing engine. Prefer deterministic calculations.
7. Validate source freshness, data tier, assumptions, and result completeness.
8. Persist the manifest, result artifact, and compact audit summary.
9. Return the conclusion, key metrics, caveats, provenance, and artifact references only.

## Task routing

| Request | Load |
|---|---|
| Market overview, prices, order book, funding, market quality | `references/task-clusters/market-research.md` |
| Strategy diagnosis, backtest, parameter search, walk-forward | `references/task-clusters/strategy-research.md` |
| Factor generation, IC, feature selection, signal quality | `references/task-clusters/factor-research.md` |
| VaR/CVaR, stress, leverage, exposure, liquidity | `references/task-clusters/risk-assessment.md` |
| Allocation, correlation, rebalancing, attribution | `references/task-clusters/portfolio-analysis.md` |
| Smart money, wallet, chain, DeFi, token or contract analysis | `references/task-clusters/onchain-defi.md` |

Do not load all task-cluster references at once.

## Context and state rules

- Keep the core instructions short; domain detail belongs in references.
- Read only the method reference required by the current decision.
- Pass explicit arguments to every operation. Do not rely on server-side conversational state.
- Store progress in the workflow manifest and durable artifacts. A checkpoint contains completed steps, IDs, paths, and warnings—not hidden reasoning.
- Return compact summaries. Large datasets belong in artifacts with pagination or sampling, not in the conversation.
- Repeated execution must be safe. Use stable workflow IDs and deterministic artifact naming where practical.
- Caches are optimizations, never proof of freshness or correctness.

## Required output

Return:
- task and scope;
- result status;
- key metrics and interpretation;
- source/provider and observed/fetched timestamps where available;
- data tier and freshness;
- assumptions, missing inputs, and warnings;
- artifact paths or stable references;
- next validation step, if the evidence is insufficient.

For manifest fields and validation, read `references/workflow-state.md`. For the immutable safety rules, read `references/safety-and-provenance.md`.
