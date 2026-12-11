import importlib
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.sqlite3")
    monkeypatch.setenv("DB_PATH", db_path)
    monkeypatch.setenv("SECRET_KEY", "test-key")
    db = importlib.import_module("db")
    db.init_db(db_path)
    app_module = importlib.reload(importlib.import_module("app"))
    app_module.DB_PATH = db_path
    return app_module.app.test_client()
