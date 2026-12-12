#!/usr/bin/env python3
"""Validate a Web3QuantMaster workflow manifest using only the Python stdlib."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import PurePosixPath, PureWindowsPath
from typing import Any

REQUIRED = {
    "schema_version", "workflow_id", "task_type", "request", "scope",
    "data_requirements", "source_policy", "run_config", "artifacts",
    "checkpoint", "status", "warnings",
}
TASK_TYPES = {
    "market_research", "strategy_research", "factor_research",
    "risk_assessment", "portfolio_analysis", "onchain_defi",
}
STATUSES = {"created", "running", "blocked", "completed", "failed"}
SECRET_KEYS = re.compile(r"(api.?key|secret|password|access.?token|private.?key|mnemonic)", re.I)


def validate(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    missing = sorted(REQUIRED - data.keys())
    if missing:
        errors.append("missing fields: " + ", ".join(missing))
    if data.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'")
    workflow_id = data.get("workflow_id")
    if not isinstance(workflow_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", workflow_id):
        errors.append("workflow_id must be 1-128 safe identifier characters")
    if data.get("task_type") not in TASK_TYPES:
        errors.append("task_type is not supported")
    if not isinstance(data.get("request"), str) or not data.get("request", "").strip():
        errors.append("request must be a non-empty string")
    for field in ("scope", "source_policy", "run_config", "checkpoint"):
        if not isinstance(data.get(field), dict):
            errors.append(f"{field} must be an object")
    for field in ("data_requirements", "artifacts", "warnings"):
        if not isinstance(data.get(field), list):
            errors.append(f"{field} must be an array")
    if data.get("status") not in STATUSES:
        errors.append("status is not supported")

    checkpoint = data.get("checkpoint")
    if isinstance(checkpoint, dict):
        for field in ("completed_steps", "pending_steps"):
            if not isinstance(checkpoint.get(field), list):
                errors.append(f"checkpoint.{field} must be an array")

    artifacts = data.get("artifacts")
    if isinstance(artifacts, list):
        for index, artifact in enumerate(artifacts):
            if not isinstance(artifact, dict):
                errors.append(f"artifacts[{index}] must be an object")
                continue
            path = artifact.get("path")
            if not isinstance(path, str) or not path.strip():
                errors.append(f"artifacts[{index}].path must be a non-empty string")
            elif (PurePosixPath(path).is_absolute() or PureWindowsPath(path).is_absolute()
                  or ".." in PurePosixPath(path).parts or ".." in PureWindowsPath(path).parts):
                errors.append(f"artifacts[{index}].path must be a safe relative path")
            if not isinstance(artifact.get("kind"), str) or not artifact.get("kind", "").strip():
                errors.append(f"artifacts[{index}].kind must be a non-empty string")

    def scan_secrets(value: Any, path: str = "$") -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                child_path = f"{path}.{key}"
                if SECRET_KEYS.search(str(key)):
                    errors.append(f"secret-like field is forbidden: {child_path}")
                scan_secrets(child, child_path)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                scan_secrets(child, f"{path}[{index}]")

    scan_secrets(data)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="path to workflow manifest JSON")
    parser.add_argument("--json", action="store_true", help="emit machine-readable result")
    args = parser.parse_args()
    try:
        with open(args.manifest, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        result = {"status": "invalid", "errors": [str(exc)]}
        print(json.dumps(result, ensure_ascii=False) if args.json else "\n".join(result["errors"]))
        return 2

    errors = validate(data)
    result = {"status": "invalid" if errors else "valid", "workflow_id": data.get("workflow_id") if isinstance(data, dict) else None, "errors": errors}
    print(json.dumps(result, ensure_ascii=False) if args.json else ("\n".join(errors) if errors else "manifest valid"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
