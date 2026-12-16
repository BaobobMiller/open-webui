# ============================================================================================== #
# Next Gen Edge-Capable AI — GEN 1                                                                #
#     Creator(s): Baobob Miller & ChatGPT                                                         #
# ============================================================================================== #
# test_toolBackports.py                           tests/gen1/tools                               #
# (Rev. v1.0.5-alpha)                                                                             #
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
import inspect
import asyncio
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BACKEND = ROOT / "backend/open_webui"


def source_functions(path, names, namespace):
    """Execute exact production function definitions without booting the server."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    functions = [
        node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in names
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

    def test_tool_documentation_and_registered_schema(self):
        ns = source_functions(
            BACKEND / "utils/tools.py",
            {"parse_description", "parse_docstring", "prepare_registered_tool_spec"},
            {"re": re, "inspect": inspect, "copy": copy},
        )
        examples = [
            "Find records.\n\n:param query: Search phrase\n:param __user__: Internal\n:return: Records",
            "Find records.\n\nArgs:\n    query (str): Search phrase\n    __user__: Internal\nReturns:\n    Records",
            "Find records.\n\nParameters\n----------\nquery : str\n    Search phrase\nReturns\n-------\nlist",
        ]
        for doc in examples:
            self.assertEqual(ns["parse_description"](doc), "Find records.")
            self.assertEqual(ns["parse_docstring"](doc), {"query": "Search phrase"})
        spec = {"description": "Authored guidance", "parameters": {
            "properties": {"query": {"type": "str"}, "__user__": {"type": "object"}},
            "required": ["query", "__user__"],
        }}
        result = ns["prepare_registered_tool_spec"](spec, examples[0], "find")
        self.assertEqual(result["description"], "Authored guidance")
        self.assertEqual(result["parameters"]["required"], ["query"])
        self.assertEqual(result["parameters"]["properties"], {
            "query": {"type": "string", "description": "Search phrase"},
        })
        self.assertIn("__user__", spec["parameters"]["properties"])

    def test_discovery_indexes_parameter_guidance(self):
        ns = source_functions(BACKEND / "utils/tool_search.py", {"_document_text"}, {})
        text = ns["_document_text"]("find", {"parameters": {"properties": {
            "q": {"description": "Search historical weather observations"},
        }}})
        self.assertIn("historical weather observations", text)

    def test_reported_browser_envelope_reaches_execution(self):
        prepare = runpy.run_path(str(BACKEND / "utils/tool_calling.py"))["prepare_tool_call"]
        approvals = []
        calls = []

        async def approve(form_data, metadata, call, tool, params):
            approvals.append(dict(params))
            return False

        async def updated(function, extra_params):
            return function

        async def open_url_in_browser(url, new_tab=False):
            calls.append((url, new_tab))
            return {"success": True}

        ns = source_functions(
            BACKEND / "utils/middleware.py",
            {"execute_tool_call", "_is_tool_result_error"},
            {"prepare_tool_call": prepare, "requires_tool_approval": approve,
             "get_updated_tool_function": updated, "JSONCodec": json, "Any": object, "time": time},
        )
        schema = {"type": "object", "properties": {
            "url": {"type": "string"}, "new_tab": {"type": "boolean"},
        }, "required": ["url"]}
        metadata = {"tools": {"open_url_in_browser": {
            "spec": {"parameters": schema}, "callable": open_url_in_browser,
        }}}
        url = "https://www.bestbuy.com/site/searchpage.jsp?id=pcat17071&st=power%201200w"
        markdown_url = "[" + url + "](" + url.replace("&", "\\&") + ")"
        for args in [{"url": url}, {"tool_name": "open_url_in_browser", "params": json.dumps({"url": markdown_url})},
                     {"tool_name": "open_url_in_browser", "params": json.dumps({"new_tab": True, "url": markdown_url})}]:
            call = {"name": "open_url_in_browser", "arguments": json.dumps(args)}
            params, result, _, _ = asyncio.run(ns["execute_tool_call"]({}, metadata, None, call))
            expected = json.loads(args["params"]) if "params" in args else args
            self.assertEqual(params, expected)
            self.assertEqual(approvals[-1], expected)
            self.assertTrue(result["success"])
            self.assertEqual(call["status"], "completed")
        self.assertEqual(calls, [(url, False), (markdown_url, False), (markdown_url, True)])
        call = {"name": "open_url_in_browser", "arguments": json.dumps({"tool_name": "fetch_page", "params": "{}"})}
        _, result, _, _ = asyncio.run(ns["execute_tool_call"]({}, metadata, None, call))
        self.assertIn("different target", result)
        self.assertEqual(call["status"], "failed")
        self.assertEqual(len(calls), 3)
        self.assertEqual(len(approvals), 3)

    def test_preserve_legitimate_dispatch_shaped_parameters(self):
        prepare = runpy.run_path(str(BACKEND / "utils/tool_calling.py"))["prepare_tool_call"]
        arguments = {"tool_name": "another", "params": "{}"}
        call = {"name": "inspect_dispatch", "arguments": json.dumps(arguments)}
        schema = {"properties": {"tool_name": {"type": "string"}, "params": {"type": "string"}}}
        self.assertIsNone(prepare(call, schema))
        self.assertEqual(json.loads(call["arguments"]), arguments)

    def test_touched_backend_modules_compile(self):
        for relative in ["main.py", "socket/main.py", "utils/tools.py", "utils/tool_search.py", "utils/tool_approval.py", "utils/middleware.py", "tools/builtin.py"]:
            path = BACKEND / relative
            compile(path.read_text(encoding="utf-8"), str(path), "exec")


if __name__ == "__main__":
    unittest.main()
