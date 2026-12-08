import sqlite3
from contextlib import closing
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

DB = Path(__file__).resolve().parent / "tasks.db"

# Дерекқорға қосылу
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

# SQL кестесін құру
def init_db():
    with closing(get_db()) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )
        """)
        conn.commit()

init_db()

# Тапсырма қосу және шығару
@app.route("/", methods=["GET", "POST"])
def home():
    with closing(get_db()) as conn:
        if request.method == "POST":
            title = request.form.get("title", "").strip()

            if title:
                conn.execute(
                    "INSERT INTO tasks (title) VALUES (?)",
                    (title,)
                )
                conn.commit()

            return redirect(url_for("home"))

        tasks = conn.execute(
            "SELECT * FROM tasks ORDER BY id"
        ).fetchall()

    return render_template("index.html", tasks=tasks)

# Тапсырманы орындалды деп белгілеу
@app.route("/done/<int:task_id>")
def done(task_id):
    with closing(get_db()) as conn:
        conn.execute(
            "UPDATE tasks SET done = 1 WHERE id = ?",
            (task_id,)
        )
        conn.commit()

    return redirect(url_for("home"))

# Тапсырманы жою
@app.route("/delete/<int:task_id>")
def delete(task_id):
    with closing(get_db()) as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )
        conn.commit()

    return redirect(url_for("home"))
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)