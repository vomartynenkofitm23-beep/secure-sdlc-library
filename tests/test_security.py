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


def login(client, card, password):
    page = client.get("/login").get_data(as_text=True)
    token = page.split('name="csrf" value="')[1].split('"')[0]
    return client.post("/login", data={"card": card, "password": password, "csrf": token})


def test_login_with_hash(client):
    assert login(client, "LB-1001", "wrong").status_code == 401
    r = login(client, "LB-1001", "koval2024")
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
    r = login(client, "LB-1002", "taras777")
    cookie = r.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie


def test_login_requires_csrf(client):
    r = client.post("/login", data={"card": "LB-1001", "password": "koval2024"})
    assert r.status_code == 400


def test_login_rate_limit(client):
    codes = [login(client, "LB-1001", f"bad{i}").status_code for i in range(6)]
    assert codes[:5] == [401] * 5 and codes[5] == 429
