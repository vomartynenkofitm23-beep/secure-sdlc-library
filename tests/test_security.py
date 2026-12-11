def test_books_search_works(client):
    r = client.get("/books?q=Франко")
    assert "Захар Беркут" in r.get_data(as_text=True)


def test_books_sqli_does_not_leak_passwords(client):
    r = client.get("/books?q=' UNION SELECT id,card_no,full_name,password FROM readers--")
    body = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "koval2024" not in body and "LB-1001" not in body
