# ============================================================================================== #
# Next Gen Edge-Capable AI — GEN 1                                                                #
#     Creator(s): Baobob Miller & ChatGPT                                                         #
# ============================================================================================== #
# test_toolBackports.py                           tests/gen1/tools                               #
# (Rev. v1.0.3-alpha)                                                                             #
# Creation: (2026-12-15)                          Last Revision: (2026-12-15)                     #
# By: Baobob Miller & ChatGPT                     By: Baobob Miller & ChatGPT                     #
#                                                                                                #
# Description:                                                                                   #
#     Isolated regression tests of production schema and dispatch functions.                     #
# ============================================================================================== #

import ast
import copy
import json
import runpy
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BACKEND = ROOT / "backend/open_webui"


def source_functions(path, names, namespace):
    """Execute exact production function definitions without booting the server."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    functions = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    if {node.name for node in functions} != set(names):
        raise AssertionError("Missing production function")
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    return namespace


class ToolBackportTests(unittest.TestCase):
    def test_openapi_constraints_and_references(self):
        ns = source_functions(
            BACKEND / "utils/tools.py",
            {"resolve_schema", "convert_openapi_to_tool_payload"},
            {"copy": copy, "OPENAPI_HTTP_METHODS": {"get", "post"}},
        )
        schema = {
            "components": {"schemas": {"Mode": {"type": "string", "enum": ["read", "write"], "description": "Operating mode"}}},
            "paths": {"/run/{id}": {"get": {"operationId": "run", "parameters": [
                {"name": "id", "in": "path", "required": True, "schema": {"type": "integer", "minimum": 1}},
                {"name": "wait", "in": "query", "schema": {"type": "integer", "minimum": 0, "maximum": 300, "default": 20}},
                {"name": "mode", "in": "query", "schema": {"$ref": "#/components/schemas/Mode"}},
                {"name": "tags", "in": "query", "schema": {"type": "array", "items": {"type": "string"}, "maxItems": 4}},
                {"name": "legacy", "in": "query"},
            ]}}},
        }
        spec = ns["convert_openapi_to_tool_payload"](schema)[0]["parameters"]
        p = spec["properties"]
        self.assertEqual(spec["required"], ["id"])
        self.assertEqual(p["id"]["minimum"], 1)
        self.assertEqual(p["wait"]["type"], "integer")
        self.assertEqual(p["wait"]["maximum"], 300)
        self.assertEqual(p["wait"]["default"], 20)
        self.assertEqual(p["mode"]["enum"], ["read", "write"])
        self.assertEqual(p["mode"]["description"], "Operating mode")
        self.assertEqual(p["tags"]["items"], {"type": "string"})
        self.assertEqual(p["tags"]["maxItems"], 4)
        self.assertEqual(p["legacy"]["type"], "string")

    def test_dispatch_one_nested_layer_and_deny_unavailable(self):
        parser = runpy.run_path(str(BACKEND / "utils/tool_calling.py"))["parse_arguments"]
        ns = source_functions(
            BACKEND / "utils/tool_search.py", {"resolve_tool_call"},
            {"parse_arguments": parser, "JSONCodec": json, "CALL_TOOL_NAME": "call_tool", "SEARCH_TOOL_NAME": "search_tools"},
        )
        resolve = ns["resolve_tool_call"]
        tools = {"call_tool": {"tool_id": "builtin:call_tool"}, "allowed": {}}

        def wrap(name, params):
            return {"tool_name": name, "params": json.dumps(params)}

        def call(arguments):
            return {"function": {"name": "call_tool", "arguments": json.dumps(arguments)}}

        for args in [wrap("allowed", {"count": 2}), wrap("call_tool", wrap("allowed", {"count": 2}))]:
            item = call(args)
            self.assertIsNone(resolve(item, tools))
            self.assertEqual(item["function"]["name"], "allowed")
            self.assertEqual(json.loads(item["function"]["arguments"]), {"count": 2})
            self.assertEqual(item["provider_function"]["name"], "call_tool")

        for name in ["disabled", "search_tools"]:
            self.assertIsNotNone(resolve(call(wrap("call_tool", wrap(name, {}))), tools))
        self.assertIsNotNone(resolve(call(wrap("call_tool", wrap("call_tool", wrap("allowed", {})))), tools))

    def test_explicit_tool_failure_without_message(self):
        ns = source_functions(
            BACKEND / "utils/middleware.py", {"_is_tool_result_error"},
            {"Any": object, "JSONCodec": json},
        )
        failed = ns["_is_tool_result_error"]
        for value in [{"success": False}, {"ok": False}, {"isError": True},
                      {"error": "failure"}, {"status": "failed"}]:
            self.assertTrue(failed(value))
            self.assertTrue(failed(json.dumps(value)))
        for value in [{"success": True}, {"ok": True}, {"isError": False},
                      {"count": 0}, [], "", None]:
            self.assertFalse(failed(value))

    def test_truncated_failure_marker_remains_detectable(self):
        ns = source_functions(
            BACKEND / "utils/middleware.py", {"_is_tool_result_error"},
            {"Any": object, "JSONCodec": json},
        )
        failed = ns["_is_tool_result_error"]
        self.assertTrue(failed("Error: tool execution failed (result truncated).\n" + '{"error":'))
        self.assertFalse(failed("A normal truncated result"))

    def test_discovery_reset_preserves_unrelated_messages(self):
        ns = source_functions(
            BACKEND / "utils/tool_search.py",
            {"strip_deferred_tools_manifest", "reset_tool_discovery"},
            {"_MANIFEST_RE": re.compile(r'\n?<available_tools>\n.*?</available_tools>', re.DOTALL)},
        )
        manifest = "<available_tools>\n- search_web\n</available_tools>"
        form = {"messages": [
            {"role": "system", "content": "Keep this instruction.\n" + manifest},
            {"role": "system", "content": [{"type": "text", "text": manifest + "\nOther instruction"}]},
            {"role": "user", "content": manifest},
        ]}
        metadata = {"deferred_tools": ["search_web"], "other": True}
        ns["reset_tool_discovery"](form, metadata)
        self.assertEqual(metadata, {"other": True})
        self.assertEqual(form["messages"][0]["content"], "Keep this instruction.")
        self.assertEqual(form["messages"][1]["content"][0]["text"], "\nOther instruction")
        self.assertEqual(form["messages"][2]["content"], manifest)
        ns["reset_tool_discovery"](form, metadata)
        self.assertEqual(form["messages"][0]["content"], "Keep this instruction.")

    def test_touched_backend_modules_compile(self):
        for relative in ["main.py", "socket/main.py", "utils/tools.py", "utils/tool_search.py", "utils/tool_approval.py", "utils/middleware.py", "tools/builtin.py"]:
            path = BACKEND / relative
            compile(path.read_text(encoding="utf-8"), str(path), "exec")


if __name__ == "__main__":
    unittest.main()
