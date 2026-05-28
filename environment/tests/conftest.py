import pytest
import sys
import os

# Make sure app.py is importable from /app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app as flask_app, _jobs


@pytest.fixture(autouse=True)
def clear_jobs():
    """Reset the in-memory job store before every test."""
    _jobs.clear()
    yield
    _jobs.clear()


@pytest.fixture
def client():
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c
