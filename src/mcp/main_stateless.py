"""CLI entry point for the experimental stateless MCP runtime.

Run with: python src/mcp/main_stateless.py
The canonical MCP entry point remains mcp.main until compatibility migration is approved.
"""
from __future__ import annotations

import sys
from pathlib import Path

_SRC_ROOT = Path(__file__).resolve().parents[1]
if str(_SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(_SRC_ROOT))

from mcp.stateless_runtime import handle_request, serve_stdio  # noqa: E402


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--count":
        import json
        print(json.dumps(handle_request({"jsonrpc": "2.0", "method": "tools/count", "id": 1}), ensure_ascii=False))
    else:
        serve_stdio()
