#!/usr/bin/env python3
import sys
import os
import json
from typing import Any, Dict
from decimal import Decimal

# Ensure project root is on sys.path so `src.*` imports work when launched by Cursor
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.server import list_tools, call_tool


def _to_jsonable(obj: Any) -> Any:
    if isinstance(obj, Decimal):
        # Convert to int if whole number, else float
        try:
            return int(obj) if obj % 1 == 0 else float(obj)
        except Exception:
            return float(obj)
    if isinstance(obj, dict):
        return {k: _to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_to_jsonable(v) for v in obj]
    return obj


def _reply(result: Any, id_val: Any) -> None:
    safe = _to_jsonable(result)
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": id_val, "result": safe}) + "\n")
    sys.stdout.flush()


def _error(code: int, message: str, id_val: Any) -> None:
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": id_val, "error": {"code": code, "message": message}}) + "\n")
    sys.stdout.flush()


def main() -> None:
    # Basic MCP initialize handshake support
    initialized = False
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req: Dict[str, Any] = json.loads(line)
        except Exception:
            _error(-32700, "Parse error", None)
            continue
        method = req.get("method")
        id_val = req.get("id")
        params = req.get("params", {}) or {}
        try:
            if method == "initialize":
                initialized = True
                _reply({
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {"listChanged": True},
                        "prompts": {},
                        "resources": {},
                    },
                    "serverInfo": {"name": "promodeagro-mcp", "version": "0.1.0"},
                }, id_val)
            elif method == "tools/list":
                _reply({"tools": list_tools()}, id_val)
            elif method == "tools/call":
                name = params.get("name")
                arguments = params.get("arguments") or {}
                result = call_tool(str(name), arguments)
                _reply({"content": [{"type": "json", "data": result}]}, id_val)
            elif method == "prompts/list":
                _reply({"prompts": []}, id_val)
            elif method == "resources/list":
                _reply({"resources": []}, id_val)
            else:
                _error(-32601, "Method not found", id_val)
        except Exception as e:
            _error(-32000, str(e), id_val)


if __name__ == "__main__":
    main()
