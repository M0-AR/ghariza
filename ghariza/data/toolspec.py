"""Turn the many tool-schema dialects into (name, description) pairs, and find tool calls in text."""
from __future__ import annotations

import ast
import json
import re
from typing import Any, Iterator

CALL_TAG = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)


def spec(d: Any) -> dict[str, str] | None:
    """{"name", "desc"} from a tool dict in OpenAI, xLAM, Glaive or ToolRet style."""
    if isinstance(d, str):
        d = loads(d)
    if not isinstance(d, dict):
        return None
    if isinstance(d.get("function"), dict):
        d = d["function"]
    name = d.get("name") or d.get("api_name") or d.get("tool_name")
    if not name:
        return None
    desc = d.get("description") or d.get("functionality") or ""
    if not desc:  # fall back to parameter names so the option is not empty
        params = d.get("parameters") or {}
        props = params.get("properties", params) if isinstance(params, dict) else {}
        desc = "Arguments: " + ", ".join(map(str, props)) if props else str(name)
    return {"name": str(name).strip(), "desc": " ".join(str(desc).split())[:400]}


def loads(s: Any) -> Any:
    """json first, then Python-literal syntax (several datasets store Python reprs)."""
    if not isinstance(s, str):
        return s
    try:
        return json.loads(s)
    except (json.JSONDecodeError, TypeError):
        try:
            return ast.literal_eval(s)
        except (ValueError, SyntaxError, MemoryError, RecursionError):
            return None


def specs(items: Any) -> list[dict[str, str]]:
    items = loads(items)
    if isinstance(items, dict):
        items = [items]
    out, seen = [], set()
    for it in items or []:
        s = spec(it)
        if s and s["name"] not in seen:
            seen.add(s["name"])
            out.append(s)
    return out


def json_objects(text: str) -> Iterator[dict]:
    """Every top-level {...} JSON object in a block of text (brace matching, string-aware)."""
    i, n = 0, len(text)
    while i < n:
        if text[i] != "{":
            i += 1
            continue
        depth, j, in_str, esc = 0, i, False, False
        while j < n:
            c = text[j]
            if in_str:
                esc = (c == "\\") and not esc
                if c == '"' and not esc:
                    in_str = False
                elif c != "\\":
                    esc = False
            elif c == '"':
                in_str = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        try:
            obj = json.loads(text[i : j + 1])
            if isinstance(obj, dict):
                yield obj
            i = j + 1
        except json.JSONDecodeError:
            i += 1


def specs_from_text(text: str) -> list[dict[str, str]]:
    """Tool definitions embedded in a system prompt."""
    out, seen = [], set()
    for obj in json_objects(text):  # objects inside a JSON list are found one by one
        s = spec(obj) if ("description" in obj or "function" in obj or "parameters" in obj) else None
        if s and s["name"] not in seen:
            seen.add(s["name"])
            out.append(s)
    return out


def calls_in(text: str) -> list[str]:
    """Tool names called in an assistant message (<tool_call>{...}</tool_call> or <functioncall> {...})."""
    names = []
    for m in CALL_TAG.finditer(text or ""):
        obj = loads(m.group(1))
        if isinstance(obj, dict) and obj.get("name"):
            names.append(str(obj["name"]))
    if not names and "<functioncall>" in (text or ""):
        for obj in json_objects(text.split("<functioncall>", 1)[1]):
            if obj.get("name"):
                names.append(str(obj["name"]))
                break
    return names
