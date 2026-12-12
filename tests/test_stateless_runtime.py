from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_ROOT))

from mcp.stateless_runtime import get_tool_catalog, handle_request, _load_handler_module, _NAMESPACE


class StatelessRuntimeTests(unittest.TestCase):
    def setUp(self):
        get_tool_catalog.cache_clear()
        _load_handler_module.cache_clear()
        for key in list(sys.modules):
            if key == _NAMESPACE or key.startswith(_NAMESPACE + "."):
                sys.modules.pop(key, None)

    def test_catalog_has_real_schemas_without_importing_handlers(self):
        catalog = get_tool_catalog()
        self.assertGreaterEqual(len(catalog), 40)
        spec = next(item for item in catalog if item["name"] == "data_fetch_ohlcv")
        self.assertIn("symbol", spec["inputSchema"]["properties"])
        self.assertFalse(any(key.startswith(_NAMESPACE + ".") for key in sys.modules))

    def test_tools_list_returns_full_schema(self):
        response = handle_request({"jsonrpc": "2.0", "method": "tools/list", "id": 2})
        self.assertIn("result", response)
        spec = next(item for item in response["result"]["tools"] if item["name"] == "run_backtest")
        self.assertIn("strategy", spec["inputSchema"]["properties"])

    def test_selected_handler_module_is_loaded_in_isolation(self):
        module = _load_handler_module("data")
        self.assertEqual(module.__name__, _NAMESPACE + ".data")
        loaded = [key for key in sys.modules if key.startswith(_NAMESPACE + ".")]
        self.assertEqual(loaded, [_NAMESPACE + ".data"])

    def test_unknown_tool_is_stable_error(self):
        response = handle_request({"jsonrpc": "2.0", "method": "tools/call", "id": 3, "params": {"name": "missing", "arguments": {}}})
        self.assertEqual(response["error"]["code"], -32602)
        self.assertEqual(response["error"]["message"], "Unknown tool")

    def test_stdio_suppresses_notification_responses(self):
        from mcp.stateless_runtime import serve_stdio
        incoming = '{"jsonrpc":"2.0","method":"notifications/initialized"}\\n{"jsonrpc":"2.0","method":"ping","id":9}\\n'
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO(incoming)), redirect_stdout(output):
            serve_stdio()
        lines = output.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(json.loads(lines[0])["id"], 9)

    def test_requests_are_independent(self):
        first = handle_request({"jsonrpc": "2.0", "method": "ping", "id": "a"})
        second = handle_request({"jsonrpc": "2.0", "method": "ping", "id": "b"})
        self.assertEqual(first["id"], "a")
        self.assertEqual(second["id"], "b")
        self.assertEqual(first["result"], second["result"])


if __name__ == "__main__":
    unittest.main()
