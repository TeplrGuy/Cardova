import json
import sqlite3
import threading
import time
from types import SimpleNamespace
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from werkzeug.serving import make_server

from app import auth, db
from app.main import app

TENANT = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
CLIENT = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
OWNER = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
OTHER = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"


@pytest.fixture
def api(monkeypatch, tmp_path):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setenv("ENTRA_TENANT_ID", TENANT)
    monkeypatch.setenv("ENTRA_CLIENT_ID", CLIENT)
    monkeypatch.setattr(
        auth,
        "_signing_keys",
        lambda tenant: SimpleNamespace(
            get_signing_key_from_jwt=lambda token: SimpleNamespace(key=private_key.public_key())
        ),
    )
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    with sqlite3.connect(db.DB_PATH) as conn:
        conn.execute("CREATE TABLE projects (id INTEGER, name TEXT, client TEXT, owner_id TEXT)")
        conn.executemany(
            "INSERT INTO projects VALUES (?, ?, ?, ?)",
            [(1, "mine", "Acme", OWNER), (2, "theirs", "Acme", OTHER)],
        )

    def token(**overrides):
        claims = {
            "iss": f"https://login.microsoftonline.com/{TENANT}/v2.0",
            "aud": CLIENT,
            "tid": TENANT,
            "oid": OWNER,
            "scp": "access_as_user",
            "exp": int(time.time()) + 300,
        }
        claims.update(overrides)
        return jwt.encode(claims, private_key, algorithm="RS256")

    return app.test_client(), token


def test_projects_require_authentication_and_scope(api):
    client, token = api
    assert client.get("/projects?client=Acme").status_code == 401
    assert client.get(
        "/projects?client=Acme", headers={"Authorization": f"Bearer {token(scp='other')}"}
    ).status_code == 403
    assert client.get(
        "/projects?client=Acme", headers={"Authorization": f"Bearer {token(aud=OTHER)}"}
    ).status_code == 401
    assert client.get(
        "/projects?client=Acme", headers={"Authorization": f"Bearer {token(exp=1)}"}
    ).status_code == 401
    assert client.get(
        "/projects?client=Acme", headers={"Authorization": f"Bearer {token(tid=OTHER)}"}
    ).status_code == 403
    assert client.get(
        "/projects?client=Acme", headers={"Authorization": "Bearer invalid"}
    ).status_code == 401


def test_missing_identity_configuration_fails_closed(api, monkeypatch):
    client, token = api
    valid_token = token()
    monkeypatch.delenv("ENTRA_CLIENT_ID")
    response = client.get(
        "/projects?client=Acme", headers={"Authorization": f"Bearer {valid_token}"}
    )
    assert response.status_code == 503


def test_project_queries_are_restricted_to_the_token_owner(api):
    client, token = api
    headers = {"Authorization": f"Bearer {token()}", "X-User-Id": OTHER}
    assert client.get("/projects?client=Acme", headers=headers).get_json() == [[1, "mine", "Acme"]]
    assert client.get("/projects/1", headers=headers).status_code == 200
    assert client.get("/projects/2", headers=headers).status_code == 404
    assert client.get("/projects", headers=headers).status_code == 400
    assert client.get("/projects", query_string={"client": "' OR 1=1 --"}, headers=headers).get_json() == []


def test_authenticated_project_over_http(api):
    _, token = api
    server = make_server("127.0.0.1", 0, app)
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    try:
        request = Request(
            f"http://127.0.0.1:{server.server_port}/projects/1",
            headers={"Authorization": f"Bearer {token()}"},
        )
        with urlopen(request, timeout=5) as response:
            assert response.status == 200
            assert response.headers["Cache-Control"] == "no-store"
            assert json.load(response) == {"id": 1, "name": "mine", "client": "Acme"}

        with pytest.raises(HTTPError) as unauthenticated:
            urlopen(f"http://127.0.0.1:{server.server_port}/projects/1", timeout=5)
        with unauthenticated.value:
            assert unauthenticated.value.code == 401

        other_user_request = Request(
            f"http://127.0.0.1:{server.server_port}/projects/1",
            headers={"Authorization": f"Bearer {token(oid=OTHER)}"},
        )
        with pytest.raises(HTTPError) as forbidden_record:
            urlopen(other_user_request, timeout=5)
        with forbidden_record.value:
            assert forbidden_record.value.code == 404
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


@pytest.mark.parametrize("target", ["https://example.com", "//example.com", "/\\example.com", "/\nexample"])
def test_redirect_rejects_nonlocal_targets(api, target):
    client, _ = api
    assert client.get("/go", query_string={"next": target}).status_code == 400


def test_redirect_accepts_local_target(api):
    client, _ = api
    response = client.get("/go", query_string={"next": "/projects?client=Acme"})
    assert response.status_code == 302
    assert response.headers["Location"] == "/projects?client=Acme"
