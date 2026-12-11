"""Бібліотечний каталог - навчальний застосунок з навмисними вразливостями."""
import os
import sqlite3

from flask import Flask, redirect, render_template, request, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "library-dev-key")  # слабкий ключ за замовчуванням

DB_PATH = os.environ.get("DB_PATH", "library.sqlite3")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/books")
def books():
    q = request.args.get("q", "")
    # R1: рядок запиту збирається з введення користувача
    sql = "SELECT id, title, author, shelf FROM books WHERE title LIKE '%" + q + "%' OR author LIKE '%" + q + "%'"
    rows = get_db().execute(sql).fetchall()
    return render_template("books.html", q=q, rows=rows)


@app.route("/feedback")
def feedback():
    # R2: відгук повертається як HTML без екранування
    text = request.args.get("text", "")
    return f"<h1>Дякуємо за відгук</h1><p>Ви написали: {text}</p>"


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        card = request.form.get("card", "")
        password = request.form.get("password", "")
        row = get_db().execute("SELECT id, password FROM readers WHERE card_no = ?", (card,)).fetchone()
        # R3: порівняння з паролем у відкритому вигляді
        if row and row["password"] == password:
            session["reader_id"] = row["id"]
            return redirect("/account")
        return render_template("login.html", error="Невірний номер квитка або пароль"), 401
    return render_template("login.html")


@app.route("/account")
def account():
    if "reader_id" not in session:
        return redirect("/login")
    db = get_db()
    reader = db.execute("SELECT card_no, full_name FROM readers WHERE id = ?", (session["reader_id"],)).fetchone()
    loans = db.execute(
        "SELECT b.title, l.due FROM loans l JOIN books b ON b.id = l.book_id WHERE l.reader_id = ?",
        (session["reader_id"],),
    ).fetchall()
    return render_template("account.html", reader=reader, loans=loans)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)  # R5: debug у робочому запуску
