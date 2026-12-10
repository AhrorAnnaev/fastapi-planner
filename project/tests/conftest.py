import os
import pytest
from pymongo import MongoClient
from fastapi.testclient import TestClient

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "mongodb://127.0.0.1:27017/planner_test")
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
from app.main import app  # noqa: E402

@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture(autouse=True)
def clean_test_database():
    client = MongoClient(TEST_DATABASE_URL, serverSelectionTimeoutMS=3000)
    name = TEST_DATABASE_URL.rsplit("/", 1)[-1].split("?", 1)[0]
    client.drop_database(name)
    yield
    client.drop_database(name)
    client.close()
