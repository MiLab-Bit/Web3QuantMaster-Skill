"""Stateless MCP runtime with AST-discovered contracts and per-handler lazy loading.

The tool catalog is read from literal TOOLS declarations without importing domain
handlers. A handler module is imported only when that specific tool is called.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
from functools import lru_cache
from typing import Any

JSONRPC_VERSION = "2.0"
PROTOCOL_VERSION = "2024-11-05"
HANDLERS_DIR = Path(__file__).with_name("handlers")
_NAMESPACE = "_web3quantmaster_lazy_handlers"


def _literal(node: ast.AST, *, field: str, module: str) -> Any:
    try:
        return ast.literal_eval(node)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{module}: TOOLS {field} must be a literal value") from exc


def _handler_name(node: ast.AST, *, module: str) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    raise ValueError(f"{module}: TOOLS handler must be a function name")


def _extract_module_tools(path: Path) -> list[dict[str, Any]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    assignment = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "TOOLS" for target in node.targets
        ):
            assignment = node.value
            break
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "TOOLS":
            assignment = node.value
            break
    if assignment is None:
        return []
    if not isinstance(assignment, (ast.List, ast.Tuple)):
        raise ValueError(f"{path.name}: TOOLS must be a literal list or tuple")

    extracted: list[dict[str, Any]] = []
    for index, item in enumerate(assignment.elts):
        if not isinstance(item, ast.Dict):
            raise ValueError(f"{path.name}: TOOLS[{index}] must be a literal dictionary")
        fields: dict[str, ast.AST] = {}
        for key_node, value_node in zip(item.keys, item.values):
            if key_node is None:
                continue
            key = _literal(key_node, field="key", module=path.name)
            if isinstance(key, str):
                fields[key] = value_node
        for required in ("name", "description", "input_schema", "handler"):
            if required not in fields:
                raise ValueError(f"{path.name}: TOOLS[{index}] missing {required}")
        name = _literal(fields["name"], field="name", module=path.name)
        description = _literal(fields["description"], field="description", module=path.name)
        input_schema = _literal(fields["input_schema"], field="input_schema", module=path.name)
        if not isinstance(name, str) or not isinstance(description, str) or not isinstance(input_schema, dict):
            raise ValueError(f"{path.name}: invalid name, description, or input_schema")
        extracted.append({
            "name": name,
            "description": description,
            "inputSchema": input_schema,
            "module": path.stem,
            "handler": _handler_name(fields["handler"], module=path.name),
        })
    return extracted


@lru_cache(maxsize=1)
def get_tool_catalog() -> tuple[dict[str, Any], ...]:
    """Read all static tool contracts without importing any handler module."""
    if not HANDLERS_DIR.is_dir():
        raise RuntimeError(f"Handler directory not found: {HANDLERS_DIR}")
    catalog: dict[str, dict[str, Any]] = {}
    for path in sorted(HANDLERS_DIR.glob("*.py")):
        if path.name == "__init__.py":
            continue
        for tool in _extract_module_tools(path):
            name = tool["name"]
            if name in catalog:
                raise ValueError(f"Duplicate MCP tool name: {name}")
            catalog[name] = tool
    return tuple(catalog[name] for name in sorted(catalog))


def _ensure_namespace() -> None:
    """Create a namespace package without executing handlers/__init__.py."""
    if _NAMESPACE in sys.modules:
        return
    package = ModuleType(_NAMESPACE)
    package.__path__ = [str(HANDLERS_DIR)]  # type: ignore[attr-defined]
    package.__package__ = _NAMESPACE
    sys.modules[_NAMESPACE] = package


@lru_cache(maxsize=64)
def _load_handler_module(module_name: str) -> ModuleType:
    """Load one handler file under a private namespace, bypassing eager package init."""
    path = HANDLERS_DIR / f"{module_name}.py"
    if not path.is_file() or path.parent != HANDLERS_DIR:
        raise ImportError(f"Unknown handler module: {module_name}")
    _ensure_namespace()
    qualified_name = f"{_NAMESPACE}.{module_name}"
    spec = importlib.util.spec_from_file_location(qualified_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load handler module: {module_name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[qualified_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(qualified_name, None)
        _load_handler_module.cache_clear()
        raise
    return module


def _error(req_id: Any, code: int, message: str, error_type: str | None = None) -> dict[str, Any]:
    error: dict[str, Any] = {"code": code, "message": message}
    if error_type:
        error["data"] = {"type": error_type}
    return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "error": error}


def handle_request(request: dict[str, Any]) -> dict[str, Any]:
    """Handle one self-contained JSON-RPC request; no conversation session is required."""
    if not isinstance(request, dict):
        return _error(None, -32600, "Invalid request")
    req_id = request.get("id")
    method = request.get("method")
    params = request.get("params") or {}
    if not isinstance(method, str) or not isinstance(params, dict):
        return _error(req_id, -32600, "Invalid request")

    try:
        if method == "initialize":
            result = {
                "protocolVersion": PROTOCOL_VERSION,
                "serverInfo": {"name": "web3quantmaster-stateless", "version": "4.1.0"},
                "capabilities": {"tools": {}},
            }
            return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "result": result}
        if method == "ping":
            return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "result": {}}
        if method == "tools/list":
            tools = [
                {"name": tool["name"], "description": tool["description"], "inputSchema": tool["inputSchema"]}
                for tool in get_tool_catalog()
            ]
            return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "result": {"tools": tools}}
        if method == "tools/count":
            return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "result": {"total": len(get_tool_catalog())}}
        if method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments", {})
            if not isinstance(name, str) or not isinstance(arguments, dict):
                return _error(req_id, -32602, "Tool name and object arguments are required")
            spec = next((item for item in get_tool_catalog() if item["name"] == name), None)
            if spec is None:
                return _error(req_id, -32602, "Unknown tool")
            try:
                module = _load_handler_module(spec["module"])
                handler = getattr(module, spec["handler"])
            except Exception as exc:
                return _error(req_id, -32603, "Handler could not be loaded", type(exc).__name__)
            try:
                result = handler(**arguments)
                return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "result": result}
            except TypeError:
                return _error(req_id, -32602, "Invalid tool arguments", "TypeError")
            except Exception as exc:
                # Avoid returning exception text that may contain credentials or provider payloads.
                return _error(req_id, -32603, "Tool execution failed", type(exc).__name__)
        return _error(req_id, -32601, "Method not found")
    except Exception as exc:
        return _error(req_id, -32603, "MCP runtime failure", type(exc).__name__)


def serve_stdio() -> None:
    """Serve newline-delimited JSON-RPC requests over stdio."""
    for line in sys.stdin:
        request = None
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            response = _error(None, -32700, "Parse error")
        else:
            response = handle_request(request)
        # JSON-RPC notifications have no id and must not receive a response.
        if isinstance(request, dict) and "id" not in request:
            continue
        sys.stdout.write(json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n")
        sys.stdout.flush()
