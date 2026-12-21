"""Proof tests for the API. Each one FAILS on the planted code."""
import re

from app.auth import hash_password
from app.main import app

c = app.test_client()
ME = {"X-User-Id": "1"}


def _ids(resp):
    return sorted(r["id"] if isinstance(r, dict) else r[0] for r in resp.get_json())


def test_planted_7_empty_client_is_400(seeded):            # work item 4211, criterion 3
    assert c.get("/projects?client=", headers=ME).status_code == 400


def test_planted_8_results_limited_to_user(seeded):        # criterion 2
    assert _ids(c.get("/projects?client=Contoso", headers=ME)) == [1]


def test_planted_2_other_users_project_hidden(seeded):     # IDOR
    assert c.get("/projects/2", headers=ME).status_code == 404


def test_planted_2_anonymous_rejected(seeded):
    assert c.get("/projects/1").status_code == 401


def test_planted_5_no_open_redirect():
    for target in ("https://evil.example", "//evil.example", "/\\evil.example"):
        loc = c.get(f"/go?next={target}").headers["Location"]
        assert "evil.example" not in loc


def test_planted_4_password_hash_is_salted_and_slow():
    h1, h2 = hash_password("a"), hash_password("a")
    assert h1 != h2 and not re.fullmatch(r"[0-9a-f]{32}", h1)
