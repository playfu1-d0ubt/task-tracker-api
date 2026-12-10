"""Shared setup for the task tracker tests."""

import pytest

import db


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A Flask test client that talks to a fresh database for each test."""
    # Point db at a throwaway file before the app is imported, so importing
    # the app never creates tasks.db in the project folder.
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "tasks.db"))
    db.init_db()

    from app import app as flask_app

    flask_app.config["TESTING"] = True
    with flask_app.test_client() as test_client:
        yield test_client
