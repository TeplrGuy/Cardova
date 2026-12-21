from urllib.parse import urlsplit

from flask import Flask, jsonify, redirect, request, g

from app import db

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/projects")
def projects():
    client = request.args.get("client", "")
    return jsonify(db.find_projects_by_client(client))


@app.get("/projects/<int:project_id>")
def project(project_id):
    row = db.get_project(project_id)
    if row is None:
        return jsonify(error="not found"), 404
    # Planted: no check that the signed-in user owns or may view this project (IDOR)
    return jsonify(id=row[0], name=row[1], client=row[2])


def _is_local(target: str) -> bool:
    parts = urlsplit(target)
    return target.startswith("/") and not target.startswith("//") and "\\" not in target \
        and not parts.scheme and not parts.netloc


@app.get("/go")
def go():
    target = request.args.get("next", "/")
    return redirect(target if _is_local(target) else "/")
