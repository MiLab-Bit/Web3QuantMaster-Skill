#!/usr/bin/env python3
"""Deterministically compact JSON tool results without changing their meaning."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any

PRESERVE_KEYS = {
    "workflow_id", "status", "summary", "metrics", "provenance",
    "source", "provider", "observed_at", "fetched_at", "data_tier",
    "_tier", "_source", "_degraded", "_warnings", "warnings",
    "assumptions", "artifacts", "error", "code",
}


def compact(value: Any, max_items: int = 20, max_string_chars: int = 1200) -> Any:
    if isinstance(value, str):
        return value if len(value) <= max_string_chars else value[:max_string_chars] + f"...[truncated {len(value) - max_string_chars} chars]"
    if isinstance(value, list):
        items = [compact(item, max_items, max_string_chars) for item in value[:max_items]]
        if len(value) > max_items:
            items.append({"_truncated_items": len(value) - max_items})
        return items
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key in PRESERVE_KEYS or len(result) < max_items:
                result[key] = compact(item, max_items, max_string_chars)
        omitted = [key for key in value if key not in result]
        if omitted:
            result["_omitted_keys"] = omitted
        return result
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-items", type=int, default=20)
    parser.add_argument("--max-string-chars", type=int, default=1200)
    args = parser.parse_args()
    if args.max_items < 1 or args.max_string_chars < 32:
        parser.error("limits must be positive (max-string-chars >= 32)")
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError as exc:
        print(json.dumps({"error": "invalid_json", "detail": str(exc)}), file=sys.stderr)
        return 2
    json.dump(compact(payload, args.max_items, args.max_string_chars), sys.stdout, ensure_ascii=False, separators=(",", ":"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
