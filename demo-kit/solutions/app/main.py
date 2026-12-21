from urllib.parse import urlsplit

from flask import Flask, abort, g, jsonify, redirect, request

from app import db

app = Flask(__name__)


@app.before_request
def load_user():
    # Demo identity only. A real service validates a Microsoft Entra ID token here.
    uid = request.headers.get("X-User-Id", "")
    g.user_id = int(uid) if uid.isdigit() else None


def current_user():
    if g.user_id is None:
        abort(401)
    return g.user_id


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/projects")
def projects():
    user = current_user()
    client = request.args.get("client", "").strip()
    if not client:  # work item 4211, criterion 3
        return jsonify(error="client is required"), 400
    rows = db.find_projects_by_client(client, owner_id=user)  # criterion 2
    return jsonify([{"id": r[0], "name": r[1], "client": r[2]} for r in rows])


@app.get("/projects/<int:project_id>")
def project(project_id):
    user = current_user()
    row = db.get_project(project_id)
    if row is None or row[3] != user:  # same answer for "missing" and "not yours"
        return jsonify(error="not found"), 404
    return jsonify(id=row[0], name=row[1], client=row[2])


def _is_local(target: str) -> bool:
    parts = urlsplit(target)
    return target.startswith("/") and not target.startswith("//") and "\\" not in target \
        and not parts.scheme and not parts.netloc


@app.get("/go")
def go():
    target = request.args.get("next", "/")
    return redirect(target if _is_local(target) else "/")
