def test_books_search_works(client):
    r = client.get("/books?q=Франко")
    assert "Захар Беркут" in r.get_data(as_text=True)


def test_books_sqli_does_not_leak_passwords(client):
    r = client.get("/books?q=' UNION SELECT id,card_no,full_name,password FROM readers--")
    body = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "koval2024" not in body and "LB-1001" not in body


def test_feedback_escapes_html(client):
    r = client.get("/feedback?text=<script>alert(1)</script>")
    body = r.get_data(as_text=True)
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body


def test_passwords_are_hashed(client, tmp_path):
    import sqlite3
    import os
    conn = sqlite3.connect(os.environ["DB_PATH"])
    stored = [r[0] for r in conn.execute("SELECT password_hash FROM readers")]
    assert all(h.startswith("scrypt:") for h in stored)
    assert "koval2024" not in stored


def test_login_with_hash(client):
    assert client.post("/login", data={"card": "LB-1001", "password": "wrong"}).status_code == 401
    r = client.post("/login", data={"card": "LB-1001", "password": "koval2024"})
    assert r.status_code == 302 and r.headers["Location"].endswith("/account")
    assert "Кобзар" not in client.get("/account").get_data(as_text=True)
    assert "Тигролови" in client.get("/account").get_data(as_text=True)


def test_security_headers(client):
    r = client.get("/")
    assert "frame-ancestors 'none'" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Frame-Options"] == "DENY"
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["Server"] == "library"


def test_session_cookie_flags(client):
    r = client.post("/login", data={"card": "LB-1002", "password": "taras777"})
    cookie = r.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
