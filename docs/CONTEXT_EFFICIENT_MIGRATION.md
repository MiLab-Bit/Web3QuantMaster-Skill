# Context-efficient migration implementation

This file tracks implementation work on the `refactor/context-efficient-skill-runtime` branch.

## Delivered in this slice

- Packaged the Skill under `skills/web3-quant-master/` with a matching Agent Skills name.
- Kept the core instruction file concise and routed task-specific guidance to references.
- Added six task-cluster references and a shared safety/provenance contract.
- Added a versioned workflow manifest schema and starter template.
- Added standard-library manifest validation and deterministic result compaction helpers.
- Added unit tests for manifest validation, path safety, secret-field rejection and compact output preservation.

## Deliberately not changed yet

- Canonical MCP server entrypoint and the existing handler registry.
- The experimental `src/mcp/main_stateless.py` because its current empty schemas and eager aggregate import are not safe to promote.
- Existing strategy, factor, risk, portfolio and on-chain engines.
- Existing root-level knowledge documents and API key guide.

## Next runtime migration

1. Create a single declarative tool contract registry with full input schemas and lazy handler module paths.
2. Replace hand-maintained `TOOL_METADATA` in the experimental stateless server with that registry.
3. Ensure tool discovery does not import domain handlers and tool execution imports only one handler.
4. Add contract parity tests against the current handler declarations.
5. Integrate manifest/checkpoint handling with CLI and MCP only after the helper contracts stabilize.

## Verification status

The files have been written to the feature branch. Unit tests and static checks must be run in a Python environment before this slice can be called verified. No model execution or paid dynamic evaluation is part of the acceptance criteria.
