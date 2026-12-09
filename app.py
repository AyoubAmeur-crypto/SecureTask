import os
from pathlib import Path
import secrets
import sqlite3

from flask import Flask, abort, g, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFProtect


def create_app(database=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=database or os.getenv("TASK_DATABASE") or Path(app.instance_path) / "tasks.sqlite3",
        SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
        MAX_CONTENT_LENGTH=16 * 1024,
    )
    CSRFProtect(app)

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(error):
        connection = g.pop("db", None)
        if connection is not None:
            connection.close()

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with app.app_context(), db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)

    @app.get("/")
    def index():
        tasks = db().execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
        completed = sum(task["completed"] for task in tasks)
        return render_template("index.html", tasks=tasks, completed=completed)

    @app.post("/tasks")
    def add_task():
        title = request.form.get("title", "").strip()
        if not 1 <= len(title) <= 120:
            abort(400, "Enter a task title between 1 and 120 characters.")
        with db() as connection:
            connection.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        return redirect(url_for("index"), code=303)

    @app.post("/tasks/<int:task_id>/complete")
    def complete_task(task_id):
        with db() as connection:
            connection.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
        return redirect(url_for("index"), code=303)

    @app.post("/tasks/<int:task_id>/delete")
    def delete_task(task_id):
        with db() as connection:
            connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return redirect(url_for("index"), code=303)

    @app.get("/health")
    def health():
        try:
            db().execute("SELECT id FROM tasks LIMIT 1").fetchone()
        except sqlite3.Error:
            return {"status": "unavailable"}, 503
        return {"status": "ok"}

    return app
