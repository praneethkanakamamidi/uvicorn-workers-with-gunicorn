#!/usr/bin/env python3
"""
Debug script to run tests and print detailed results.
Run from project root: python scripts/run_tests_debug.py
"""
import subprocess
import sys
from pathlib import Path

# Ensure we're in project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def print_header(text: str, char: str = "="):
    """Print a section header."""
    print(f"\n{char * 60}")
    print(f"  {text}")
    print(f"{char * 60}\n")


def run_tests():
    """Run pytest with verbose output and capture results."""
    print_header("Running Tests", "=")
    print(f"Project root: {PROJECT_ROOT}")
    print()

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )

    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)

    return result.returncode


def run_api_smoke_test():
    """Quick smoke test: hit the app endpoints directly (app must NOT be running)."""
    print_header("API Smoke Test (TestClient)", "-")
    try:
        from fastapi.testclient import TestClient
        from app.main import app

        client = TestClient(app)

        endpoints = [
            ("/", "Root"),
            ("/health", "Health"),
            ("/info", "Info"),
        ]

        for path, name in endpoints:
            response = client.get(path)
            status = "✓ PASS" if response.status_code == 200 else "✗ FAIL"
            print(f"  {name:10} GET {path:10} -> {response.status_code} {status}")
            print(f"    Response: {response.json()}")
        print()

    except Exception as e:
        print(f"  ERROR: {e}")
        return 1
    return 0


def main():
    print_header("Gunicorn + Uvicorn Demo - Test & Debug", "=")
    print("This script runs tests and prints results for debugging.\n")

    # 1. API smoke test (quick, no server needed)
    smoke_ok = run_api_smoke_test() == 0

    # 2. Full pytest run
    test_ok = run_tests() == 0

    # Summary
    print_header("Summary", "=")
    print(f"  Smoke test:  {'PASS' if smoke_ok else 'FAIL'}")
    print(f"  Pytest:      {'PASS' if test_ok else 'FAIL'}")
    print()

    if smoke_ok and test_ok:
        print("  All checks passed. ✓\n")
        return 0
    else:
        print("  Some checks failed. See output above. ✗\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
