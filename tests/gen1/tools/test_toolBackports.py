# ============================================================================================== #
# Next Gen Edge-Capable AI — GEN 1                                                                #
#     Creator(s): Baobob Miller & ChatGPT                                                         #
# ============================================================================================== #
# test_toolBackports.py                           tests/gen1/tools                               #
# (Rev. v1.0.2-alpha)                                                                             #
# Creation: (2026-12-15)                          Last Revision: (2026-12-17)                     #
# By: Baobob Miller & ChatGPT                     By: Baobob Miller & ChatGPT                     #
#                                                                                                #
# Description:                                                                                   #
#     Isolated regression tests of production schema and dispatch functions.                     #
# ============================================================================================== #

import ast
import asyncio
import fnmatch
import sys
import types
from unittest.mock import patch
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
            {"parse_arguments": parser, "JSONCodec": json, "CALL_TOOL_NAME": "call_tool", "SEARCH_TOOL_NAME": "search_tools", "LEARN_TOOL_NAME": "learn_tool_usage"},
        )
        resolve = ns["resolve_tool_call"]
        tools = {"call_tool": {"tool_id": "builtin:call_tool"}, "allowed": {}, "learn_tool_usage": {}}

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

        for name in ["disabled", "search_tools", "learn_tool_usage"]:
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

    def test_three_stage_discovery_and_learning(self):
        class Config:
            @staticmethod
            async def get(key, default=None):
                self.assertEqual(key, "chat.tool_search.engine")
                return "bm25"

        utils = BACKEND / "utils/tool_search.py"
        ns = source_functions(
            BACKEND / "utils/misc.py", {"bm25_scores"},
            {"math": math, "Counter": Counter, "Sequence": Sequence},
        )
        ns.update(fnmatch=fnmatch, JSONCodec=json, Config=Config,
                  DEFAULT_SEARCH_COUNT=5, MAX_SEARCH_COUNT=20, LISTING_DESCRIPTION_MAX_CHARS=100,
                  tokenize=lambda text: re.findall(r"\w+", (text or "").lower()))
        source_functions(utils, {"rank_deferred_tools", "search_deferred_tools", "_document_text",
                         "abbreviate_tool_description", "available_tool_specs", "summarize_tool_matches",
                         "learn_tool_definitions", "build_deferred_tools_listing"}, ns)
        module = types.ModuleType("open_webui.utils.tool_search")
        module.__dict__.update(ns, ToolSearchError=ValueError)
        builtin = source_functions(
            BACKEND / "tools/builtin.py", {"search_tools", "learn_tool_usage"},
            {"Request": object, "JSONCodec": json},
        )
        description = "A" * 130 + " plutoniumexample"
        schema = {"name": "search_web", "description": description, "parameters": {
            "properties": {"url": {"type": "string", "description": "privateparamword"}}}}
        tools = {"search_web": {"spec": schema}, "open_url": {"spec": {"name": "open_url", "description": "Open a URL"}}}
        tools.update({f"search_item_{i:02d}": {"spec": {"name": f"search_item_{i:02d}", "description": "Item"}} for i in range(30)})
        metadata = {"tools": tools, "deferred_tools": ["search_web"],
                    "tool_search_extra_specs": {"filter_tool": {"name": "filter_tool", "description": "Direct filter tool"}}}

        async def check():
            async def search(query, count=5):
                return json.loads(await builtin["search_tools"](query, count, __metadata__=metadata))
            async def learn(names):
                return json.loads(await builtin["learn_tool_usage"](names, __metadata__=metadata))

            inventory = await search("*")
            self.assertEqual(len(inventory["tools"]), 33)
            self.assertEqual([x["name"] for x in inventory["tools"]], sorted(set(tools) | {"filter_tool"}))
            self.assertEqual(len((await search("Search*"))["tools"]), 31)
            self.assertEqual([x["name"] for x in (await search("*web*"))["tools"]], ["search_web"])
            self.assertEqual(len((await search("search_item_0?"))["tools"]), 10)
            self.assertEqual((await search(""))["tools"], [])
            self.assertEqual((await search("missing*"))["tools"], [])
            match = (await search("search_web"))["tools"][0]
            self.assertEqual(set(match), {"name", "description", "deferred"})
            self.assertTrue(match["deferred"])
            self.assertEqual(len(match["description"]), 100)
            self.assertTrue(match["description"].endswith("…"))
            self.assertIn(match["description"], ns["build_deferred_tools_listing"](tools, ["search_web"]))
            self.assertEqual((await search("plutoniumexample"))["tools"], [match])
            self.assertEqual((await search("privateparamword"))["tools"], [])
            result = await learn(["search_web", "filter_tool", "missing", "*", "search_web"])
            self.assertEqual(result["unavailable"], ["missing", "*"])
            self.assertEqual(result["tools"][0], {**schema, "deferred": True})
            self.assertFalse(result["tools"][1]["deferred"])
            self.assertIn("error", await learn([]))
            self.assertNotIn("deferred", schema)
        with patch.dict(sys.modules, {"open_webui.utils.tool_search": module}):
            asyncio.run(check())

    def test_three_stage_registration_and_collision(self):
        path = BACKEND / "utils/tool_search.py"
        names = {"SEARCH_TOOL_NAME": "search_tools", "LEARN_TOOL_NAME": "learn_tool_usage",
                 "CALL_TOOL_NAME": "call_tool"}
        async def config():
            return {"defer_threshold": 5, "always_loaded": ["direct"],
                    "defer_builtin_tools": True, "list_tools": True}
        utilities = types.ModuleType("open_webui.utils.tools")
        async def wrap(func, extra, introspection):
            return func
        utilities.get_async_tool_function_and_apply_extra_params = wrap
        utilities.get_builtin_function_introspection = lambda func: None
        utilities.get_builtin_tool_spec = lambda func: {"name": func.__name__, "description": "test"}
        builtin = types.ModuleType("open_webui.tools.builtin")
        async def search_tools():
            pass
        async def learn_tool_usage():
            pass
        builtin.search_tools, builtin.learn_tool_usage = search_tools, learn_tool_usage
        ns = source_functions(path, {"select_deferred_tools", "abbreviate_tool_description",
                              "build_deferred_tools_listing", "apply_tool_search"},
                              {**names, "JSONCodec": json, "fnmatch": fnmatch, "get_tool_search_config": config,
                               "LISTING_DESCRIPTION_MAX_CHARS": 100,
                               "add_or_update_system_message": lambda text, messages, append: [text] + messages})
        async def check():
            tools = {"deferred": {"spec": {"name": "deferred", "description": "A long definition"}},
                     "direct": {"spec": {"name": "direct", "description": "Direct"}}}
            metadata = {"tools": tools}
            form = {"messages": []}
            deferred = await ns["apply_tool_search"](form, metadata, tools, [
                {"type": "function", "function": {"name": "inlet", "description": "Direct inlet"}}])
            self.assertEqual(deferred, {"deferred"})
            self.assertEqual(set(tools), {"deferred", "direct", *names.values()})
            self.assertIn("learn_tool_usage", form["messages"][0])
            self.assertIn("inlet", metadata["tool_search_extra_specs"])
            self.assertEqual(tools["call_tool"]["spec"]["parameters"]["required"], ["calls"])
            for name in names.values():
                collision = {name: {"spec": {"name": name}}}
                self.assertEqual(await ns["apply_tool_search"]({"messages": []}, {}, collision), set())
                self.assertEqual(set(collision), {name})
        with patch.dict(sys.modules, {"open_webui.utils.tools": utilities, "open_webui.tools.builtin": builtin}):
            asyncio.run(check())

    def test_touched_backend_modules_compile(self):
        for relative in ["main.py", "socket/main.py", "utils/tools.py", "utils/tool_search.py", "utils/misc.py", "utils/tool_approval.py", "tools/builtin.py"]:
            path = BACKEND / relative
            compile(path.read_text(encoding="utf-8"), str(path), "exec")


if __name__ == "__main__":
    unittest.main()
