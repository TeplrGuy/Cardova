# Written by Copilot cloud agent for bug 4301 (acceptance criterion 3).
import pytest

from app.main import app


@pytest.mark.parametrize("target", ["https://evil.example", "//evil.example", "/\\evil.example"])
def test_external_targets_go_home(target):
    resp = app.test_client().get("/go", query_string={"next": target})
    assert resp.status_code == 302 and resp.headers["Location"] in ("/", "http://localhost/")


def test_local_target_kept():
    resp = app.test_client().get("/go", query_string={"next": "/projects"})
    assert resp.headers["Location"].endswith("/projects")
