# Data Directory

## Mapping Track

- `dev.jsonl` — Input-label pairs for evaluation (NFC normalized, no NBSP)
  - Format: `{"input": "France", "label": "Paris"}` (one per line)
- `gold.jsonl` — Canonical answers for scoring (same format)

## Long-Context Track

- `dev.txt` — Long document with `[REQ_START]` and `[REQ_END]` markers
- `gold.txt` — Canonical requirement titles (one per line, Markdown list format)
  - Example:
    ```
    - Req: Canvas must support fit view and zoom.
    - Req: User can save workflow as JSON.
    ```

## Agentic Track

- `dev.jsonl` — User specifications (one per line)
  - Format: `{"spec": "Create a workflow that fetches data from an API and saves it to a database."}`
- No gold file needed; validation is schema-based (nodes + connections)

## Notes

- All text files must be NFC normalized
- No NBSP characters allowed
- Use UTF-8 encoding

