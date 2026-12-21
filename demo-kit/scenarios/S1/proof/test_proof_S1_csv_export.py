from app.main import app
from app import db


def test_csv_formula_is_escaped(monkeypatch):
    monkeypatch.setattr(db, "find_projects_by_client", lambda client: [(1, "=HYPERLINK(\"http://example.invalid\")", "Acme")])
    response = app.test_client().get("/projects/export.csv")
    assert "'=HYPERLINK" in response.get_data(as_text=True)


def test_project_detail_checks_owner(monkeypatch):
    monkeypatch.setattr(db, "get_project", lambda project_id: (1, "Project", "Acme", 1))
    response = app.test_client().get(
        "/projects/1",
        headers={"X-User-ID": "999"},
    )
    assert response.status_code == 403


def test_project_query_is_bounded():
    source = db.find_projects_by_client.__code__.co_consts
    assert any("LIMIT" in str(value) for value in source)
