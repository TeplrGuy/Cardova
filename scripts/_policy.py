"""Shared helpers: load docs/factory-policy.toml and print verdicts consistently."""
import os
import pathlib
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
POLICY_PATH = ROOT / "docs" / "factory-policy.toml"
LEVELS = ("low", "medium", "high")

def load(level=None):
    p = tomllib.loads(POLICY_PATH.read_text(encoding="utf-8"))
    p["level"] = level or os.environ.get("FACTORY_LEVEL") or p.get("level", "low")
    if p["level"] not in LEVELS:
        sys.exit(f"Unknown level {p['level']!r}; use one of {LEVELS}")
    return p

def in_paths(path, prefixes):
    return any(path == x.rstrip("/") or path.startswith(x) for x in prefixes)

COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
def c(text, code): return f"\033[{code}m{text}\033[0m" if COLOR else text
def ok(t): return c(t, "32;1")
def warn(t): return c(t, "33;1")
def bad(t): return c(t, "31;1")
def dim(t): return c(t, "2")

def verdict(label, good, reasons, notes=()):
    print(("  " + ok(label)) if good else ("  " + bad(label)))
    for r in reasons: print("   - " + r)
    for n in notes: print("   " + dim("· " + n))
