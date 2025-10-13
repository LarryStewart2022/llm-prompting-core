#!/usr/bin/env python3
"""
Ollama client handshake test.
"""
import argparse
import sys
from pathlib import Path

# Add project root to path to import llm module
sys.path.append(str(Path(__file__).parent.parent))

from llm.ollama_client import (
    list_models as ollama_list_models,
    generate as ollama_generate,
    DEFAULT_MODEL_NAME,
)

def test_ollama_connection(model_name: str) -> bool:
    """Test connectivity to Ollama. Succeeds if server responds to list_models.

    If the requested model is present, also attempts a tiny generate call; otherwise,
    connectivity alone is considered a pass (models can be installed later).
    """
    try:
        print(f"Testing connection to Ollama (model hint: {model_name})")
        models = ollama_list_models()
        names = {m.get("name") for m in models}
        print(f"Available models: {sorted(names) if names else '[]'}")

        if model_name in names:
            resp = ollama_generate(prompt="ping", model=model_name, options={"num_predict": 5})
            txt = (resp.get("response") or "").strip()
            print("✓ Generate OK (truncated):", txt[:80])
        else:
            print("✓ Server reachable; model not installed yet (skipping generate)")
        return True
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Test Ollama client connection")
    parser.add_argument("--model", default="llama3:8b", help="Model name to test")
    
    args = parser.parse_args()
    
    if not test_ollama_connection(args.model):
        sys.exit(1)

if __name__ == "__main__":
    main()
