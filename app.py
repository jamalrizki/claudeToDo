"""
A simple Flask to-do list webapp.

Run:
    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000 in your browser.
"""

import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)
DB_PATH = Path(__file__).parent / "todos.db"


def get_db():
    """Open a SQLite connection scoped to this request."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the todos table if it doesn't exist."""
    with closing(sqlite3.connect(DB_PATH)) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                text      TEXT    NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                created   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.commit()


def row_to_dict(row):
    return {
        "id": row["id"],
        "text": row["text"],
        "completed": bool(row["completed"]),
        "created": row["created"],
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/todos", methods=["GET"])
def list_todos():
    rows = get_db().execute(
        "SELECT id, text, completed, created FROM todos ORDER BY id DESC"
    ).fetchall()
    return jsonify([row_to_dict(r) for r in rows])


@app.route("/api/todos", methods=["POST"])
def create_todo():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text is required"}), 400

    db = get_db()
    cur = db.execute("INSERT INTO todos (text) VALUES (?)", (text,))
    db.commit()
    row = db.execute(
        "SELECT id, text, completed, created FROM todos WHERE id = ?",
        (cur.lastrowid,),
    ).fetchone()
    return jsonify(row_to_dict(row)), 201


@app.route("/api/todos/<int:todo_id>", methods=["PATCH"])
def update_todo(todo_id):
    data = request.get_json(silent=True) or {}
    db = get_db()
    row = db.execute("SELECT id FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        return jsonify({"error": "not found"}), 404

    if "completed" in data:
        db.execute(
            "UPDATE todos SET completed = ? WHERE id = ?",
            (1 if data["completed"] else 0, todo_id),
        )
    if "text" in data:
        text = (data["text"] or "").strip()
        if text:
            db.execute("UPDATE todos SET text = ? WHERE id = ?", (text, todo_id))
    db.commit()

    row = db.execute(
        "SELECT id, text, completed, created FROM todos WHERE id = ?",
        (todo_id,),
    ).fetchone()
    return jsonify(row_to_dict(row))


@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    db = get_db()
    db.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    db.commit()
    return "", 204


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
