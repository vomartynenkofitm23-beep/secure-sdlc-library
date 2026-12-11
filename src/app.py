"""Бібліотечний каталог - навчальний застосунок з навмисними вразливостями."""
import logging
import os
import sqlite3

from flask import Flask, redirect, render_template, request, session
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("SECRET_KEY не задано: передайте ключ через змінну оточення (CONF-1)")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "0") == "1",
)

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Embedder-Policy": "require-corp",
    "Server": "library",
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
audit = logging.getLogger("audit")

DB_PATH = os.environ.get("DB_PATH", "library.sqlite3")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.after_request
def set_security_headers(resp):
    resp.headers.update(SECURITY_HEADERS)
    if request.path in ("/login", "/account"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/books")
def books():
    q = request.args.get("q", "")
    pattern = f"%{q}%"
    rows = get_db().execute(
        "SELECT id, title, author, shelf FROM books WHERE title LIKE ? OR author LIKE ?", (pattern, pattern)
    ).fetchall()
    return render_template("books.html", q=q, rows=rows)


@app.route("/feedback")
def feedback():
    text = request.args.get("text", "")[:500]
    return render_template("feedback.html", text=text)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        card = request.form.get("card", "")
        password = request.form.get("password", "")
        row = get_db().execute("SELECT id, password_hash FROM readers WHERE card_no = ?", (card,)).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            session.clear()
            session["reader_id"] = row["id"]
            audit.info("login ok card=%s ip=%s", card, request.remote_addr)
            return redirect("/account")
        audit.warning("login failed card=%s ip=%s", card[:32], request.remote_addr)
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
    app.run(
        host=os.environ.get("FLASK_HOST", "127.0.0.1"),
        port=int(os.environ.get("FLASK_PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
