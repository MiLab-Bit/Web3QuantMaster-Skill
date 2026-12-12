# Web3QuantMaster Context-Efficient Architecture

Status: proposed architecture baseline
Scope: Agent Skills interface, MCP discovery/execution boundary, deterministic analysis, and workflow state.
Compatibility target: preserve the existing read-only research product and public Python APIs unless a separately reviewed migration says otherwise.

## 1. Design objective

Reduce prompt/context overhead without reducing analytical correctness, data provenance, or safety. The target is not "shorter prompts at any cost"; it is the smallest sufficient context for each task, with deterministic work moved to code and durable state moved out of the conversation.

## 2. Existing baseline and constraints

The repository already contains a large Python codebase (the handoff records 158 Python files and approximately 42k lines under src), a five-layer architecture contract in src/core_lib/interfaces.py, a domain-split MCP handler registry, an engine registry with lazy imports, and an experimental src/mcp/main_stateless.py.

Important findings from the current master snapshot:
- The canonical MCP entrypoint remains src/mcp/main.py; main_stateless.py is a separate experimental implementation.
- main_stateless.py has a hand-maintained TOOL_METADATA table that duplicates tool names/dependencies.
- Its tools/list response emits empty input schemas, so clients cannot discover actual argument contracts.
- Its lazy handler lookup imports mcp.handlers, whose package aggregator imports all handler modules; this is not true per-tool lazy loading.
- The root SKILL.md is a monolithic skill document and references SOUL.md, REFERENCE.md, API_KEYS_GUIDE.md, and refs/.
- The current skill frontmatter does not use the Agent Skills required name/description-only minimum consistently and the skill's directory/name relationship should be normalized in the packaged skill directory.
- Existing safety fixes in trade_safety.py must be preserved: invalid/non-finite order parameters and absent/invalid/insufficient orderbook depth must not be treated as verified safe liquidity. Unknown slippage must remain explicitly unverified.
- The public product boundary is read-only analysis: no exchange order submission, no personalized buy/sell instructions.

These are source-level observations, not a claim that the full test suite has been run in this refactor.

## 3. Target principles

### P1. Progressive disclosure
Load only:
1. Skill catalog metadata for discovery;
2. the short SKILL.md core when activated;
3. one task-cluster reference when the task is classified;
4. a specific method reference only when that method is needed;
5. scripts/data only when execution requires them.

No default loading of the full knowledge base.

### P2. Just-in-time retrieval
References are indexed by task cluster and method. The skill routes by task type and names the exact reference path. It must not instruct the agent to read every reference.

### P3. Code-first deterministic work
Use existing engines for numerical operations: backtests, factor statistics, portfolio optimization, risk metrics, orderbook/slippage calculations, and data-quality checks. The model interprets the request, selects a validated operation, and explains results; it must not manually approximate numeric outputs that the engine can calculate.

### P4. Stateless and reentrant calls
Each operation receives all required inputs explicitly or resolves them from explicitly named data sources. No business correctness may depend on prior conversation turns, process-local mutable session state, or an undocumented cache. Repeated identical requests over identical versioned inputs should produce equivalent outputs, subject to declared data-source freshness.

### P5. Externalized workflow state
Persist durable artifacts outside model context:
- request manifest;
- source/data snapshot references and timestamps;
- run configuration;
- result artifact paths;
- warnings and degraded-data markers;
- validation/audit report;
- resumable checkpoint.

Conversation text is not the system of record.

### P6. Compact tool contracts and outputs
Tool descriptions explain when to use a tool, not its entire domain manual. Input schemas remain complete. Outputs return concise summaries, stable IDs, provenance, warnings, and artifact references. Large arrays/tables are written to artifacts and paged or summarized.

### P7. Lazy capability loading
Discover tool metadata without importing heavy handler modules. Import only the selected handler at call time. Metadata and handler contracts must have one source of truth; do not maintain a second hand-edited tool catalogue.

### P8. Fail-closed data and safety semantics
Never silently turn missing, stale, synthetic, estimated, malformed, or insufficient data into a verified result. Preserve source, timestamp, freshness, tier, and degradation markers. Any unknown critical risk input remains unknown, not safe.

### P9. Explicit capability boundaries
The Skill can orchestrate read-only research and local calculations. It cannot execute live trades, custody assets, sign transactions, or convert analysis into user-specific buy/sell instructions.

### P10. Context lifecycle
The host may unload task references after a phase. Durable state must be recoverable from artifacts; the skill must not rely on the model retaining previously loaded reference text.

## 4. Target architecture

```
Agent / Harness
  └─ Skill Catalog (name + concise description)
      └─ skills/web3-quant-master/SKILL.md
          ├─ task router
          ├─ safety and provenance invariants
          └─ on-demand references/
              ├─ task-clusters/
              ├─ data-provenance/
              ├─ backtesting/
              ├─ factor-research/
              ├─ risk/
              ├─ portfolio/
              ├─ onchain-defi/
              └─ reporting/
                  |
                  v
          Workflow Manifest (JSON; externalized state)
                  |
                  v
          Operation Contract / MCP
              ├─ metadata catalog (static, lightweight)
              ├─ schema registry (complete JSON Schema)
              ├─ lazy handler resolver
              └─ stateless request dispatcher
                  |
                  v
          Domain handlers → Engines → Data adapters → Core contracts
                  |
                  v
          Compact result + artifact references + provenance
```

The existing five-layer code architecture remains authoritative. This proposal adds a context/workflow boundary; it does not replace the domain layers.

## 5. Skill package layout

```
skills/web3-quant-master/
  SKILL.md
  references/
    task-router.md
    safety-and-provenance.md
    task-clusters/
      market-research.md
      strategy-backtest.md
      factor-research.md
      risk-assessment.md
      portfolio-analysis.md
      onchain-defi.md
    methods/
      data-quality.md
      walk-forward.md
      slippage-and-liquidity.md
      output-contract.md
  assets/
    workflow-manifest.schema.json
    workflow-manifest.template.json
  scripts/
    validate_manifest.py
    compact_result.py
```

The existing root-level documents remain compatibility documentation during migration. Do not delete or duplicate the knowledge base wholesale. References should point to existing authoritative documents where possible.

## 6. Workflow manifest

A workflow is a portable, versioned input/output envelope. Minimum fields:
- schema_version
- workflow_id
- task_type
- request
- scope (assets, chains, exchanges, interval, time range)
- data_requirements
- source_policy
- run_config
- artifacts
- checkpoint
- status
- warnings

The manifest must not contain API secrets. Credentials remain in environment/config providers. A checkpoint records completed steps and artifact references, not hidden model reasoning.

## 7. MCP stateless/lazy contract

- Keep canonical server compatibility until a tested migration is approved.
- Tool metadata must be sourced from the same contract as each handler's input schema.
- tools/list must return real schemas; no placeholder empty properties.
- Handler resolution must import only the selected handler module, not the entire handlers package.
- Each tools/call is self-contained and validates input before execution.
- Do not require a server-side conversational session for domain correctness.
- Caches may optimize retrieval, but must be keyed, bounded, freshness-aware, and correctness-neutral.
- Large results should support concise mode and artifact/pagination references.
- Error responses should be stable, typed, and concise; do not expose secrets or full stack traces.

## 8. Data provenance contract

Every externally sourced analytical result should carry, where applicable:
- source/provider;
- observed_at and fetched_at (UTC);
- requested and actual time range;
- symbol/chain/exchange/market identifiers;
- freshness/staleness status;
- data tier (live/cache/estimated/offline);
- missing intervals / quality flags;
- assumptions and transformations.

Estimated or cached data must never be described as live. Missing orderbook depth must not be described as verified low slippage.

## 9. Execution and context budget

Default sequence:
1. classify request;
2. load one task-cluster reference;
3. identify missing required inputs;
4. create or load a workflow manifest;
5. fetch only required data;
6. run deterministic engine(s);
7. validate provenance and result invariants;
8. write durable artifacts;
9. return compact report.

A phase should pass only the minimum handoff to the next phase: workflow_id, status, artifact paths, warnings, and unresolved inputs. Do not carry full raw datasets or the entire reference corpus between phases.

## 10. Migration plan

### Phase A — Architecture and compatibility
- Record this design.
- Add a packaged Agent Skill with progressive disclosure.
- Keep existing root SKILL.md as a compatibility pointer during transition.
- Add workflow manifest schema/template and a standard-library static validator.

### Phase B — Runtime foundation
- Replace duplicate hard-coded stateless metadata with a single declarative registry.
- Preserve real input schemas.
- Implement per-handler lazy import.
- Add concise output and artifact conventions.
- Keep the canonical MCP entrypoint unchanged until compatibility tests cover the new path.

### Phase C — Workflow state and provenance
- Add manifest load/save/checkpoint helpers.
- Add provenance validation and compact result serialization.
- Do not persist credentials or chain-of-thought.

### Phase D — Domain migration
- Migrate task clusters one at a time, starting with market data + data quality, then backtest, risk, portfolio, and on-chain/DeFi.
- Reuse current engines; do not create parallel calculation implementations.
- Preserve public API compatibility and existing tests.

### Phase E — Verification
- Static checks: Skill layout/frontmatter, JSON schema/template validity, path safety, tool registry/schema consistency, no credential leakage.
- Unit tests: manifest roundtrip, deterministic compacting, per-handler lazy import, stateless request isolation, provenance and stale-data semantics.
- Existing safety tests remain mandatory.
- No paid model execution or dynamic model calibration is required for this refactor.

## 11. Non-goals
- No live trading or order execution.
- No model API calls, paid inference, model calibration, or multi-model evaluation.
- No rewrite of all 42k lines in one pass.
- No replacement of the existing numerical engines with LLM arithmetic.
- No removal of legacy docs or APIs before compatibility is demonstrated.

## 12. Acceptance gates
1. Skill is a valid Agent Skills package with matching folder/name and concise core instructions.
2. Task references are loaded selectively.
3. Manifest can be validated and resumed without conversation history.
4. Deterministic operations use existing engines.
5. MCP discovery returns complete schemas without importing all handlers.
6. Tool execution imports only the selected handler.
7. Outputs are compact and preserve provenance/degradation markers.
8. Existing read-only and fail-closed safety semantics are unchanged.
9. Tests and static checks report actual results; no unrun test is described as passing.
