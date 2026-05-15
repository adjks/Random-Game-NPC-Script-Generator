from __future__ import annotations

import json
import re
from collections.abc import Iterable


_FENCE_RE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL | re.IGNORECASE)


def _strip_markdown_fences(text: str) -> str:
    match = _FENCE_RE.match(text)
    if match:
        return match.group(1).strip()
    return text.strip()


def _stringify_content_blocks(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ("text", "content"):
            item = value.get(key)
            if isinstance(item, str):
                return item
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, Iterable):
        parts = []
        for item in value:
            text = _stringify_content_blocks(item)
            if text:
                parts.append(text)
        return "".join(parts)
    if value is None:
        return ""
    return str(value)


def _candidate_objects(text: str):
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            parsed, end = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            yield parsed, text[index : index + end]


def parse_json_object(text: object) -> dict:
    cleaned = _strip_markdown_fences(_stringify_content_blocks(text))

    for candidate in (cleaned,):
        if not candidate:
            continue
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            parsed = None
        if isinstance(parsed, dict):
            return parsed

    for parsed, _raw in _candidate_objects(cleaned):
        return parsed

    return {}
