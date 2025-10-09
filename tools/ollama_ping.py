#!/usr/bin/env python3
"""
Ollama client handshake test.
"""
import argparse
import sys
from pathlib import Path

# Add llm module to path
sys.path.append(str(Path(__file__).parent.parent))

from llm.ollama_client import OllamaClient

def test_ollama_connection(model_name):
    """Test connection to Ollama with given model."""
    try:
        client = OllamaClient()
        
        # Test basic connection
        print(f"Testing connection to Ollama with model: {model_name}")
        
        # Simple ping test
        response = client.generate(
            prompt="Hello, this is a test.",
            model=model_name,
            max_tokens=10
        )
        
        print(f"✓ Connection successful")
        print(f"Response: {response}")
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
