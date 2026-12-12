# Workflow state and compact handoffs

## Manifest

Use `assets/workflow-manifest.template.json` as the starting point and validate it with:

```bash
python skills/web3-quant-master/scripts/validate_manifest.py path/to/manifest.json
```

A manifest records explicit request scope, data requirements, source policy, run configuration, artifacts, checkpoints, status, and warnings. It is the durable workflow record; conversation history is not.

## Checkpoint contract

A checkpoint should contain:
- completed step identifiers;
- input and output artifact references;
- data snapshot IDs and timestamps;
- engine/tool name and version when available;
- validation status and unresolved inputs.

Do not store chain-of-thought, credentials, or raw datasets in the checkpoint.

## Re-entry

A resumed task must be able to:
1. load the manifest;
2. verify its schema version and referenced artifacts;
3. inspect completed steps and warnings;
4. execute only missing or invalidated steps;
5. update the manifest atomically where the host filesystem permits.

If required artifacts are absent, stale, or incompatible, mark the step blocked and request or refetch the missing evidence. Do not silently reconstruct state from conversation memory.

## Compact outputs

Prefer a result envelope containing `workflow_id`, `status`, `summary`, `metrics`, `provenance`, `warnings`, and `artifacts`. Put large arrays, traces, and tables in files. The `compact_result.py` helper truncates large values deterministically; it does not validate analytical correctness.
