# ============================================================================================== #
# Next Gen Edge-Capable AI — GEN 1                                                                #
#     Creator(s): Baobob Miller & ChatGPT                                                         #
# ============================================================================================== #
# test_toolBackports.py                           tests/gen1/tools                               #
# (Rev. v1.0.1-alpha)                                                                             #
# Creation: (2026-12-15)                          Last Revision: (2026-12-16)                     #
# By: Baobob Miller & ChatGPT                     By: Baobob Miller & ChatGPT                     #
#                                                                                                #
# Description:                                                                                   #
#     Isolated regression tests of production schema and dispatch functions.                     #
# ============================================================================================== #

import ast
import math
import re
import unicodedata
from collections import Counter
from typing import Sequence
import copy
import json
import runpy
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

    def test_shared_bm25_and_acronym_boundaries(self):
        ns = source_functions(
            BACKEND / "utils/misc.py", {"bm25_scores"},
            {"math": math, "Counter": Counter, "Sequence": Sequence},
        )
        score = ns["bm25_scores"]
        self.assertEqual(score([], ["search"]), [])
        self.assertEqual(score([[], []], ["search"]), [0.0, 0.0])
        self.assertEqual(score([["search"]], []), [0.0])
        self.assertEqual(score([["search"]], ["absent"]), [0.0])
        values = score([["search", "search"], ["browse"], ["open"]], ["search"])
        self.assertGreater(values[0], 0)
        self.assertEqual(values[1:], [0.0, 0.0])

        tree = ast.parse((BACKEND / "utils/tool_search.py").read_text(encoding="utf-8"))
        camel = next(node for node in tree.body if isinstance(node, ast.Assign)
                     and any(isinstance(target, ast.Name) and target.id == "_CAMEL_RE"
                             for target in node.targets))
        env = {"re": re}
        exec(compile(ast.Module(body=[camel], type_ignores=[]), "<camel>", "exec"), env)
        self.assertEqual(env["_CAMEL_RE"].split("getURLs"), ["get", "URLs"])
        self.assertEqual(env["_CAMEL_RE"].split("getIDs"), ["get", "IDs"])
        self.assertEqual(env["_CAMEL_RE"].split("HTTPServer"), ["HTTP", "Server"])

    def test_lexical_search_with_production_stemmer(self):
        try:
            import regex
            from snowballstemmer import stemmer
        except ImportError:
            self.skipTest("Production regex and snowballstemmer dependencies not installed")
        tree = ast.parse((BACKEND / "utils/tool_search.py").read_text(encoding="utf-8"))
        names = {"_WORD_RE", "_CAMEL_RE", "_CJK_RE", "_STEMMER"}
        assignments = [node for node in tree.body if isinstance(node, ast.Assign)
                       and any(isinstance(target, ast.Name) and target.id in names
                               for target in node.targets)]
        ns = source_functions(
            BACKEND / "utils/misc.py", {"bm25_scores"},
            {"math": math, "Counter": Counter, "Sequence": Sequence},
        )
        ns.update(re=re, regex=regex, stemmer=stemmer, unicodedata=unicodedata,
                  DEFAULT_SEARCH_COUNT=5, MAX_SEARCH_COUNT=20)
        exec(compile(ast.Module(body=assignments, type_ignores=[]), "<tokenizer>", "exec"), ns)
        source_functions(BACKEND / "utils/tool_search.py",
                         {"tokenize", "_document_text", "search_deferred_tools"}, ns)
        self.assertEqual(ns["tokenize"]("searching"), ns["tokenize"]("search"))
        self.assertEqual(ns["tokenize"]("中文"), ["中文"])
        candidates = {
            "search_web": {"description": "Search public pages"},
            "open_url": {"description": "Open a page"},
            "other": {"description": "Unrelated", "parameters": {
                "properties": {"value": {"description": "search"}}}},
        }
        self.assertEqual(ns["search_deferred_tools"]("searching", candidates), ["search_web"])
        self.assertEqual(ns["search_deferred_tools"]("open_url", candidates), ["open_url"])

    def test_touched_backend_modules_compile(self):
        for relative in ["main.py", "socket/main.py", "utils/tools.py", "utils/tool_search.py", "utils/misc.py", "utils/tool_approval.py"]:
            path = BACKEND / relative
            compile(path.read_text(encoding="utf-8"), str(path), "exec")


if __name__ == "__main__":
    unittest.main()
