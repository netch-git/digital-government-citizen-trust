"""Minimal YAML loader that uses PyYAML when installed, else a stdlib fallback.

Supports the subset of YAML used across config/*.yaml:
- nested mappings (2-space or arbitrary consistent indentation)
- block lists (`- item`) and inline lists (`["a", "b"]`)
- literal block scalars (`|`)
- quoted and unquoted strings, ints, floats, booleans, null
- full-line and inline `#` comments (outside quotes)
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any


def _strip_comment(line: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or line[idx - 1].isspace():
                return line[:idx].rstrip()
    return line.rstrip()


def _parse_scalar(val: str) -> Any:
    s = val.strip()
    if s == "" or s.lower() in ("null", "none", "~"):
        return None
    if s.lower() == "true":
        return True
    if s.lower() == "false":
        return False
    if s.startswith("[") and s.endswith("]"):
        try:
            return ast.literal_eval(s)
        except (ValueError, SyntaxError):
            inner = s[1:-1].strip()
            if not inner:
                return []
            return [_parse_scalar(part) for part in inner.split(",")]
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        try:
            return ast.literal_eval(s)
        except (ValueError, SyntaxError):
            return s[1:-1]
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        pass
    return s


def _parse_fallback(text: str) -> Any:
    raw_lines = text.splitlines()
    tokens: list[tuple[int, str]] = []
    i = 0
    n = len(raw_lines)

    while i < n:
        stripped = _strip_comment(raw_lines[i])
        if not stripped.strip():
            i += 1
            continue
        indent = len(stripped) - len(stripped.lstrip(" "))
        content = stripped.lstrip(" ")
        tokens.append((indent, content))
        if content.endswith("|"):
            block_lines: list[str] = []
            block_indent: int | None = None
            i += 1
            while i < n:
                nxt = raw_lines[i]
                if not nxt.strip():
                    block_lines.append("")
                    i += 1
                    continue
                cur_indent = len(nxt) - len(nxt.lstrip(" "))
                if cur_indent <= indent:
                    break
                if block_indent is None:
                    block_indent = cur_indent
                block_lines.append(nxt[block_indent:])
                i += 1
            tokens[-1] = (indent, content[:-1] + " __BLOCK__:" + repr("\n".join(block_lines).strip("\n")))
            continue
        i += 1

    def parse_node(idx: int, min_indent: int) -> tuple[Any, int]:
        if idx >= len(tokens):
            return None, idx
        cur_indent, content = tokens[idx]
        if cur_indent < min_indent:
            return None, idx
        if content.startswith("- ") or content == "-":
            items: list[Any] = []
            while idx < len(tokens):
                ind, line = tokens[idx]
                if ind != cur_indent or not (line.startswith("- ") or line == "-"):
                    break
                item_str = line[2:].strip() if line.startswith("- ") else ""
                idx += 1
                if item_str == "":
                    val, idx = parse_node(idx, cur_indent + 1)
                    items.append(val)
                elif ":" in item_str and not item_str.startswith(("'", '"', "[")):
                    # Inline mapping inside list item
                    k, v = item_str.split(":", 1)
                    obj: dict[str, Any] = {k.strip(): _parse_scalar(v) if v.strip() else None}
                    while idx < len(tokens) and tokens[idx][0] > cur_indent:
                        sub_val, idx = parse_node(idx, tokens[idx][0])
                        if isinstance(sub_val, dict):
                            obj.update(sub_val)
                    items.append(obj)
                else:
                    items.append(_parse_scalar(item_str))
            return items, idx

        mapping: dict[str, Any] = {}
        while idx < len(tokens):
            ind, line = tokens[idx]
            if ind != cur_indent or line.startswith("- ") or line == "-":
                break
            if ":" not in line:
                idx += 1
                continue
            key_part, val_part = line.split(":", 1)
            key = str(_parse_scalar(key_part.strip()))
            rest = val_part.strip()
            idx += 1
            if rest.startswith("__BLOCK__:"):
                mapping[key] = ast.literal_eval(rest[len("__BLOCK__:"):])
            elif rest == "":
                if idx < len(tokens) and tokens[idx][0] > cur_indent:
                    child, idx = parse_node(idx, tokens[idx][0])
                    mapping[key] = child
                else:
                    mapping[key] = None
            else:
                mapping[key] = _parse_scalar(rest)
        return mapping, idx

    result, _ = parse_node(0, 0)
    return result if result is not None else {}


def load_yaml_file(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text)
    except ModuleNotFoundError:
        return _parse_fallback(text)
