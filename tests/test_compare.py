import json

import pytest

from scripts import compare
from scripts.compare import load_json, matched


def test_jsonl_local_review_findings_match_answer_key(tmp_path):
    path = tmp_path / "findings.jsonl"
    findings = [
        {"file": "app/db.py", "line": 13, "claim": "SQL injection via string formatting"},
        {"file": "app/main.py", "line": 30, "claim": "Open redirect"},
    ]
    path.write_text("\n".join(json.dumps(finding) for finding in findings), encoding="utf-8")
    item = {"file": "app/db.py", "lines": (13,), "keywords": ["injection"]}

    assert matched(item, load_json(path)) == findings[:1]


def test_load_json_preserves_existing_formats_and_reports_bad_jsonl(tmp_path):
    path = tmp_path / "findings.json"
    finding = {"path": "app/main.py", "body": "Open redirect", "line": 30}
    for data in ([finding], {"findings": [finding]}):
        path.write_text(json.dumps(data), encoding="utf-8")
        assert load_json(path) == [finding]

    path.write_text(json.dumps(finding) + "\nnot-json\n", encoding="utf-8")
    with pytest.raises(ValueError, match="invalid JSON finding"):
        load_json(path)


def test_comparison_marks_unsupplied_surfaces_as_not_available(tmp_path, monkeypatch, capsys):
    path = tmp_path / "findings.jsonl"
    path.write_text(
        json.dumps({"file": "app/db.py", "line": 13, "claim": "SQL injection"}),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        compare,
        "git_show",
        lambda _: "## S1\n- [SQL] file=app/db.py | lines=13 | severity=High | keywords=injection",
    )
    monkeypatch.setattr("sys.argv", ["compare.py", "S1", "--local", str(path)])

    compare.main()

    output = capsys.readouterr().out
    assert "Local=0, GitHub=N/A, Azure DevOps=N/A" in output
