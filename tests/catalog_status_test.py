#!/usr/bin/env python3
"""Checks the README Status column parser. Run: python3 tests/catalog_status_test.py"""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("catalog", Path(__file__).resolve().parent.parent / "scripts" / "generate-catalog.py")
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)

cases = {
    "Alternative to unslop, with presets.": "Alternative to `unslop`",
    "Lighter alternative to new-public-project: settings only.": "Alternative to `new-public-project`",
    "Alternative to the built-in /code-review. Three lenses.": "Alternative to `/code-review`",
    "Turn AI-looking UI into a designed interface.": "Primary",
    "Mentions an alternative to unslop mid-sentence.": "Primary",
}
for description, want in cases.items():
    got = catalog.status(description)
    assert got == want, f"{description!r}: got {got!r}, want {want!r}"
print(f"ok - {len(cases)} status cases")
