from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import requests


DEFAULT_OLLAMA_BASE_URL: str = "http://localhost:11434"
DEFAULT_MODEL_NAME: str = "gpt-oss:latest"


def _join_url(base_url: str, path: str) -> str:
    if base_url.endswith("/"):
        base = base_url[:-1]
    else:
        base = base_url
    if not path.startswith("/"):
        endpoint = "/" + path
    else:
        endpoint = path
    return base + endpoint


def list_models(base_url: str = DEFAULT_OLLAMA_BASE_URL) -> List[Dict[str, Any]]:
    """
    Return the list of locally available Ollama models.

    Equivalent to: GET /api/tags
    """
    url = _join_url(base_url, "/api/tags")
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    payload = response.json()
    return payload.get("models", [])


def generate(
    prompt: str,
    model: str = DEFAULT_MODEL_NAME,
    base_url: str = DEFAULT_OLLAMA_BASE_URL,
    stream: bool = False,
    options: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Call Ollama /api/generate with a prompt. By default uses model 'gpt-oss:latest'.

    Returns the JSON response. If stream=True, returns the last message received
    after consuming the stream.
    """
    url = _join_url(base_url, "/api/generate")
    body: Dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "stream": stream,
    }
    if options:
        body["options"] = options

    headers = {"Content-Type": "application/json"}
    with requests.post(url, data=json.dumps(body), headers=headers, stream=stream, timeout=None) as resp:
        resp.raise_for_status()
        if not stream:
            return resp.json()

        last: Dict[str, Any] = {}
        for line in resp.iter_lines(decode_unicode=True):
            if not line:
                continue
            try:
                chunk = json.loads(line)
                last = chunk
            except json.JSONDecodeError:
                # Skip non-JSON keepalives
                continue
        return last


__all__ = ["list_models", "generate", "DEFAULT_MODEL_NAME", "DEFAULT_OLLAMA_BASE_URL"]


