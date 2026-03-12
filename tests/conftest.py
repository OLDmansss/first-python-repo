import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Must be set before importing application modules.
TEST_DB_PATH = Path(__file__).resolve().parent / "test.db"
os.environ.setdefault("DATABASE_URL", f"sqlite:///{TEST_DB_PATH}")
os.environ.setdefault("SECRET_KEY", "test-secret-key-123456")
os.environ.setdefault("SCHEDULER_ENABLED", "false")
os.environ.setdefault("APP_ENV", "test")

from app.api.deps import get_db
from app.core.database import Base
from app.main import app
from app.seed.seed_data import run


SQLALCHEMY_DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    run(session_factory=TestingSessionLocal)
    yield


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def admin_token(client: TestClient) -> str:
    resp = client.post('/api/auth/login', json={'username': 'admin', 'password': 'Admin123!'})
    assert resp.status_code == 200
    return resp.json()['data']['access_token']


@pytest.fixture()
def customer_token(client: TestClient) -> str:
    resp = client.post('/api/auth/login', json={'username': 'customer01', 'password': 'Customer123!'})
    assert resp.status_code == 200
    return resp.json()['data']['access_token']


@pytest.fixture()
def service_token(client: TestClient) -> str:
    resp = client.post('/api/auth/login', json={'username': 'service01', 'password': 'Service123!'})
    assert resp.status_code == 200
    return resp.json()['data']['access_token']


@pytest.fixture()
def engineer_token(client: TestClient) -> str:
    resp = client.post('/api/auth/login', json={'username': 'engineer01', 'password': 'Engineer123!'})
    assert resp.status_code == 200
    return resp.json()['data']['access_token']


def auth_header(token: str) -> dict[str, str]:
    return {'Authorization': f'Bearer {token}'}
