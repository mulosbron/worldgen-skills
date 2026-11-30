#!/usr/bin/env python3
"""
mcp_server_stub.py
Lists and runs the plate-tectonics-worlds tools through a single JSON CLI/dispatcher
interface, so LLM agents or automation pipelines can call them easily.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = Path(__file__).resolve().parent / "tool_definitions.json"


def load_schemas() -> dict:
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def run_tool(tool_name: str, params: dict) -> dict:
    schemas = load_schemas()
    tool_map = {t["name"]: t for t in schemas["tools"]}
    if tool_name not in tool_map:
        return {"ok": False, "error": f"Unknown tool: {tool_name}. Available tools: {list(tool_map.keys())}"}

    tool = tool_map[tool_name]
    script_path = ROOT_DIR / tool["script"]
    cmd = [sys.executable, str(script_path)]

    for key, val in params.items():
        flag = "--" + key.replace("_", "-")
        if isinstance(val, bool):
            if val:
                cmd.append(flag)
        elif val is not None:
            cmd.extend([flag, str(val)])

    proc = subprocess.run(cmd, capture_output=True, text=True)
    return {
        "ok": proc.returncode == 0,
        "tool": tool_name,
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip()
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified tool runner for plate-tectonics-worlds.")
    parser.add_argument("--list", action="store_true", help="List all registered tools and their parameters")
    parser.add_argument("--call", help="Name of the tool to call")
    parser.add_argument("--args", default="{}", help="Tool parameters as JSON")
    args = parser.parse_args()

    if args.list:
        print(json.dumps(load_schemas(), ensure_ascii=False, indent=2))
        return 0

    if not args.call:
        parser.error("Pass either --list or --call.")

    params = json.loads(args.args)
    result = run_tool(args.call, params)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
