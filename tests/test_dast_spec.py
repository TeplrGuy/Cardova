import importlib.util
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.main import app

ROOT = Path(__file__).resolve().parent.parent


def test_dast_specs_cover_application_routes():
    spec_dir = ROOT / ".github" / "zap"
    specs = [
        json.loads((spec_dir / name).read_text(encoding="utf-8"))
        for name in ("openapi.json", "authenticated.json")
    ]
    actual = {
        (re.sub(r"<(?:[^:<>]+:)?([^<>]+)>", r"{\1}", rule.rule), method.lower())
        for rule in app.url_map.iter_rules()
        if rule.endpoint != "static"
        for method in rule.methods - {"HEAD", "OPTIONS"}
    }
    documented = [
        {(path, method) for path, operations in spec["paths"].items() for method in operations}
        for spec in specs
    ]
    assert documented[0].isdisjoint(documented[1])
    assert documented[0] | documented[1] == actual


def test_synthetic_fixture_requires_explicit_test_mode():
    env = os.environ.copy()
    env.pop("DYNAMIC_TEST_MODE", None)
    result = subprocess.run(
        [sys.executable, "-m", "scripts.dast_test_server"],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=10, check=False,
    )
    assert result.returncode != 0
    assert "DYNAMIC_TEST_MODE=1 is required" in result.stderr


def test_dast_hook_restricts_synthetic_token_to_fixture_projects(monkeypatch):
    module_spec = importlib.util.spec_from_file_location(
        "dast_auth_hook", ROOT / ".github" / "zap" / "auth_hook.py"
    )
    hook = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(hook)
    base = "http://127.0.0.1:5001"
    monkeypatch.setenv("DAST_FIXTURE_URL", base)
    monkeypatch.setattr(hook, "urlopen", lambda *args, **kwargs: io.BytesIO(b'{"token":"synthetic"}'))
    calls = []

    def add_rule(*args, **kwargs):
        calls.append((args, kwargs))
        return "OK"

    hook.zap_started(SimpleNamespace(replacer=SimpleNamespace(add_rule=add_rule)), "unused")
    pattern = calls[0][1]["url"]
    assert re.fullmatch(pattern, f"{base}/projects?client=synthetic-client")
    assert re.fullmatch(pattern, f"{base}/projects/1")
    assert not re.fullmatch(pattern, f"{base}/health")
    assert not re.fullmatch(pattern, "http://example.org/projects/1")

    monkeypatch.setenv("DAST_FIXTURE_URL", "https://example.org")
    with pytest.raises(ValueError, match="local HTTP fixture"):
        hook.zap_started(None, "unused")
