from __future__ import annotations

import ast
from pathlib import Path
from typing import Any


def load_yaml_like(path: str | Path) -> dict[str, Any]:
    """Load the small YAML subset used by scenario/config files without PyYAML."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    root: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(-1, root)]

    for raw in lines:
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        text = line.strip()
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]

        if text.startswith("- "):
            item_text = text[2:].strip()
            if not isinstance(parent, list):
                raise ValueError(f"List item without list parent: {raw}")
            if ":" in item_text:
                key, value = _split_key_value(item_text)
                item: dict[str, Any] = {key: _parse_scalar(value) if value else {}}
                parent.append(item)
                if not value:
                    stack.append((indent, item[key]))
                else:
                    stack.append((indent, item))
            else:
                parent.append(_parse_scalar(item_text))
            continue

        key, value = _split_key_value(text)
        if value:
            parent[key] = _parse_scalar(value)
            continue

        next_container: Any = [] if _next_significant_is_list(lines, raw) else {}
        parent[key] = next_container
        stack.append((indent, next_container))

    return root


def _split_key_value(text: str) -> tuple[str, str]:
    if ":" not in text:
        raise ValueError(f"Expected key/value line: {text}")
    key, value = text.split(":", 1)
    return key.strip(), value.strip()


def _parse_scalar(value: str) -> Any:
    if value == "":
        return {}
    if value in {"true", "True"}:
        return True
    if value in {"false", "False"}:
        return False
    if value in {"null", "None"}:
        return None
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        try:
            return int(value)
        except ValueError:
            try:
                return float(value)
            except ValueError:
                return value.strip('"\'')


def _next_significant_is_list(lines: list[str], current_raw: str) -> bool:
    try:
        start = lines.index(current_raw) + 1
    except ValueError:
        return False
    current_indent = len(current_raw) - len(current_raw.lstrip(" "))
    for candidate in lines[start:]:
        clean = candidate.split("#", 1)[0].rstrip()
        if not clean.strip():
            continue
        indent = len(clean) - len(clean.lstrip(" "))
        if indent <= current_indent:
            return False
        return clean.strip().startswith("- ")
    return False

