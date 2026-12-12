from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = ROOT / "scripts" / "validate_manifest.py"
COMPACTOR_PATH = ROOT / "scripts" / "compact_result.py"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


validator = load_module("validate_manifest", VALIDATOR_PATH)
compactor = load_module("compact_result", COMPACTOR_PATH)


def valid_manifest():
    return {
        "schema_version": "1.0",
        "workflow_id": "wf-test-001",
        "task_type": "market_research",
        "request": "Inspect BTC spot market data",
        "scope": {"assets": ["BTC"], "exchanges": ["binance"]},
        "data_requirements": [],
        "source_policy": {"allowed_tiers": ["live", "cache"]},
        "run_config": {},
        "artifacts": [],
        "checkpoint": {"completed_steps": [], "pending_steps": [], "updated_at": None},
        "status": "created",
        "warnings": [],
    }


class ManifestValidationTests(unittest.TestCase):
    def test_valid_manifest(self):
        self.assertEqual(validator.validate(valid_manifest()), [])

    def test_missing_required_field(self):
        data = valid_manifest()
        del data["scope"]
        self.assertTrue(any("scope" in item for item in validator.validate(data)))

    def test_path_traversal_rejected(self):
        data = valid_manifest()
        data["artifacts"] = [{"path": "../secret.txt", "kind": "report"}]
        self.assertTrue(any("safe relative path" in item for item in validator.validate(data)))

    def test_absolute_path_rejected(self):
        data = valid_manifest()
        data["artifacts"] = [{"path": "/tmp/report.json", "kind": "report"}]
        self.assertTrue(any("safe relative path" in item for item in validator.validate(data)))

    def test_secret_fields_rejected(self):
        data = valid_manifest()
        data["run_config"] = {"api_key": "do-not-store"}
        self.assertTrue(any("secret-like" in item for item in validator.validate(data)))

    def test_non_object_rejected(self):
        self.assertTrue(validator.validate([]))


class ResultCompactionTests(unittest.TestCase):
    def test_preserves_provenance_and_truncates_rows(self):
        payload = {
            "status": "completed",
            "provenance": {"provider": "example"},
            "rows": list(range(100)),
        }
        result = compactor.compact(payload, max_items=5)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["provenance"]["provider"], "example")
        self.assertEqual(result["rows"][-1], {"_truncated_items": 95})

    def test_preserves_warning_and_tier_fields(self):
        payload = {"_tier": "cache", "_warnings": ["stale"], "debug_blob": "x"}
        result = compactor.compact(payload, max_items=1)
        self.assertEqual(result["_tier"], "cache")
        self.assertEqual(result["_warnings"], ["stale"])
        self.assertIn("_omitted_keys", result)


if __name__ == "__main__":
    unittest.main()
