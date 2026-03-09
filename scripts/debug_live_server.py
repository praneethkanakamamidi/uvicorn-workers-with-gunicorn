#!/usr/bin/env python3
"""
Debug script to test a live running server (Gunicorn/Uvicorn or Docker).
Run the server first, then: python scripts/debug_live_server.py

Set BASE_URL to test different environments (default: http://localhost:8000)
"""
import os
import sys
from pathlib import Path
from typing import Tuple

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


def print_header(text: str, char: str = "="):
    """Print a section header."""
    print(f"\n{char * 60}")
    print(f"  {text}")
    print(f"{char * 60}\n")


def test_endpoint(url: str, name: str) -> Tuple[bool, str]:
    """Test a single endpoint. Returns (success, message)."""
    try:
        import urllib.request
        import json

        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = resp.read().decode()
            try:
                parsed = json.loads(data)
                return True, json.dumps(parsed, indent=2)
            except json.JSONDecodeError:
                return True, data
    except Exception as e:
        return False, str(e)


def main():
    print_header("Live Server Debug", "=")
    print(f"  Base URL: {BASE_URL}")
    print(f"  (Set BASE_URL env var to change)\n")

    endpoints = [
        ("/", "Root"),
        ("/health", "Health"),
        ("/info", "Info"),
    ]

    all_ok = True
    for path, name in endpoints:
        url = f"{BASE_URL.rstrip('/')}{path}"
        ok, result = test_endpoint(url, name)
        status = "✓ PASS" if ok else "✗ FAIL"
        print(f"  {name:10} GET {path}")
        print(f"    Status: {status}")
        print(f"    Response:\n{_indent(result, 6)}")
        if not ok:
            all_ok = False
        print()

    print_header("Summary", "-")
    print(f"  Result: {'All endpoints OK ✓' if all_ok else 'Some endpoints failed ✗'}\n")
    return 0 if all_ok else 1


def _indent(text: str, spaces: int) -> str:
    """Indent each line of text."""
    prefix = " " * spaces
    return "\n".join(prefix + line for line in text.splitlines())


if __name__ == "__main__":
    sys.exit(main())
