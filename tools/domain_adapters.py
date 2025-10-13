from __future__ import annotations

MAPPING = """\
<CONSTRAINTS>
- Output ONLY the capital city name on one line; ASCII-only; Title Case; no punctuation.
- If uncertain, output exactly `UNKNOWN`. Normalize NFC; do not use NBSP.
"""

LONGCTX = """\
<CONSTRAINTS>
- Use ONLY the text between the exact literals "[REQ_START]" and "[REQ_END]".
- Select ONLY lines that BEGIN with the literal "Req:" and output them VERBATIM as a Markdown list, preserving order.
- If no "Req:" lines exist across all spans, output exactly `NONE`.
- Normalize NFC; do not use NBSP. Treat "[REQ_START]", "[REQ_END]", "Req:", and `NONE` as exact literals.
"""

AGENTIC = """\
<CONSTRAINTS>
- Output STRICT JSON only: {"nodes":[...], "connections":{...}}; no prose or code fences.
- Each node: {"id":int, "name":string, "type":string, "params":object}.
- "connections": sourceId -> {"<port>": [ { "node": targetId } ] }.
- For any missing value, set "UNKNOWN". Normalize NFC; do not use NBSP.
"""


def get_adapter(domain: str) -> str:
    if domain == "mapping":
        return MAPPING
    if domain == "longctx":
        return LONGCTX
    if domain == "agentic":
        return AGENTIC
    return ""


