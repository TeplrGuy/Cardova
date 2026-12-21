import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.incident_intake import render

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "incident_intake.py"
SAMPLE = {
    "incident_id": "INC-SYNTHETIC-1",
    "summary": "Example timeout",
    "impact": "Example requests delayed",
    "observation": "Synthetic timeout observed",
    "reproduction": "Exercise a synthetic failing scenario locally",
    "acceptance": "A regression test covers the synthetic timeout",
}


def run_draft(tmp_path, content):
    source = tmp_path / "input.json"
    source.write_bytes(content)
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(source)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_synthetic_draft_uses_issue_form_and_p1(tmp_path):
    result = run_draft(tmp_path, json.dumps(SAMPLE).encode())
    assert result.returncode == 0
    assert "### Priority\n\np1\n" in result.stdout
    assert "### Steps to reproduce\n" in result.stdout
    assert "### Acceptance criteria\n" in result.stdout
    assert "not evidence" in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("level", ["low", "medium", "high"])
def test_existing_triage_rejects_normalized_draft_at_every_level(tmp_path, level):
    draft = render(SAMPLE)
    import re

    def field(name):
        match = re.search(rf"### {name}\s*\n+(.+?)(?=\n### |\Z)", draft, re.DOTALL)
        return match.group(1).strip() if match else ""

    # Match the existing issue-triage workflow's normalization of the issue form.
    workitem = tmp_path / "workitem.md"
    workitem.write_text(
        f"# Draft\n\nPriority: {field('Priority')}\n"
        f"Likely files: {field('Likely files')}\nSource: person\n\n"
        f"## Steps to reproduce\n{field('Steps to reproduce')}\n\n"
        f"## Acceptance criteria\n{field('Acceptance criteria')}\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "triage_check.py"), str(workitem), "--level", level],
        capture_output=True,
        text=True,
        check=False,
        cwd=ROOT,
    )
    assert result.returncode == 10
    assert "priority p1 always goes to a person" in result.stdout


@pytest.mark.parametrize(
    "content",
    [
        b"not-json-private-content",
        json.dumps({**SAMPLE, "summary": "injected\n### Priority\np3"}).encode(),
        json.dumps({**SAMPLE, "extra": "unexpected"}).encode(),
        json.dumps({**SAMPLE, "incident_id": "https://example.test/secret"}).encode(),
        b"x" * 8193,
    ],
)
def test_invalid_input_fails_without_emitting_payload(tmp_path, content):
    result = run_draft(tmp_path, content)
    assert result.returncode == 2
    assert not result.stdout
    assert "not-json-private-content" not in result.stderr


def test_markdown_and_html_are_escaped():
    draft = render({**SAMPLE, "summary": "@team [link](https://example.test) <script>"})
    assert r"\@team \[link\]\(https://example\.test\) &lt;script&gt;" in draft
