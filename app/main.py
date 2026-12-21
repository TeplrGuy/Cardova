import csv
import io

from flask import Flask, jsonify, redirect, request, g, Response

from app import db

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/projects")
def projects():
    client = request.args.get("client", "")
    return jsonify(db.find_projects_by_client(client))


@app.get("/projects/export.csv")
def export_projects_csv():
    client = request.args.get("client", "")
    rows = db.find_projects_by_client(client)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "name", "client"])
    for project_id, name, project_client in rows:
        writer.writerow([project_id, name, project_client])
    return Response(output.getvalue(), mimetype="text/csv")


@app.get("/projects/<int:project_id>")
def project(project_id):
    row = db.get_project(project_id)
    if row is None:
        return jsonify(error="not found"), 404
    # Planted: no check that the signed-in user owns or may view this project (IDOR)
    return jsonify(id=row[0], name=row[1], client=row[2])


@app.get("/go")
def go():
    # Planted: open redirect
    return redirect(request.args.get("next", "/"))
