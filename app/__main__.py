import os

from waitress import serve

from app import db
from app.main import app


def main():
    db.initialize_schema()
    serve(
        app,
        host=os.environ.get("APP_HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8000")),
    )


if __name__ == "__main__":
    main()
