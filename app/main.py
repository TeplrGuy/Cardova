from urllib.parse import urlsplit

from flask import Flask, jsonify, redirect, request

from app import db
from app.auth import current_user

app = Flask(__name__)


@app.after_request
def security_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    )
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/projects")
def projects():
    user = current_user()
    client = request.args.get("client", "").strip()
    if not client:
        return jsonify(error="client is required"), 400
    return jsonify(db.find_projects_by_client(client, user))


@app.get("/projects/<int:project_id>")
def project(project_id):
    row = db.get_project(project_id, current_user())
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(id=row[0], name=row[1], client=row[2])


@app.get("/go")
def go():
    target = request.args.get("next", "/")
    if (
        not target.startswith("/")
        or target.startswith("//")
        or "\\" in target
        or any(ord(char) < 32 or ord(char) == 127 for char in target)
    ):
        return jsonify(error="invalid redirect"), 400
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return jsonify(error="invalid redirect"), 400
    return redirect(target)
