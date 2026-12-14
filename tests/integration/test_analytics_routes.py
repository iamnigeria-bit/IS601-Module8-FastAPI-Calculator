import secrets

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from app.database import Base
from app.routes import get_db


@pytest.fixture
def analytics_client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", secrets.token_hex(32))

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    def override_db():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_db

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()


def login_account(client, username):
    credentials = {
        "email": f"{username}@example.com",
        "password": "AnalyticsTest123!",
    }

    response = client.post(
        "/register",
        json={"username": username, **credentials},
    )
    assert response.status_code == 201

    response = client.post("/login", json=credentials)
    assert response.status_code == 200


def save_calculation(client, a, b, operation):
    response = client.post(
        "/calculations",
        json={"a": a, "b": b, "type": operation},
    )
    assert response.status_code == 201


def test_analytics_requires_authentication(analytics_client):
    response = analytics_client.get("/reports/calculations")
    assert response.status_code == 401


def test_analytics_empty_history(analytics_client):
    login_account(analytics_client, "emptyuser")
    response = analytics_client.get("/reports/calculations")
    assert response.status_code == 200
    assert response.json()["total_calculations"] == 0


def test_analytics_statistics(analytics_client):
    client = analytics_client
    login_account(client, "reportuser")

    save_calculation(client, 20, 10, "add")
    save_calculation(client, 5, 5, "add")
    save_calculation(client, 10, 5, "multiply")

    response = client.get("/reports/calculations")
    assert response.status_code == 200

    report = response.json()
    assert report["total_calculations"] == 3
    assert report["average_result"] == 30
    assert report["average_operand"] == 9.17
    assert report["favorite_operation"] == "add"


def test_analytics_operation_filter(analytics_client):
    client = analytics_client
    login_account(client, "filteruser")

    save_calculation(client, 20, 10, "add")
    save_calculation(client, 10, 5, "multiply")

    response = client.get(
        "/reports/calculations?operation=multiply"
    )
    assert response.status_code == 200
    assert response.json()["total_calculations"] == 1
    assert response.json()["average_result"] == 50


def test_analytics_invalid_filter(analytics_client):
    login_account(analytics_client, "invaliduser")

    response = analytics_client.get(
        "/reports/calculations?operation=invalid"
    )
    assert response.status_code == 400


def test_analytics_user_isolation(analytics_client):
    client = analytics_client

    login_account(client, "firstuser")
    save_calculation(client, 20, 10, "add")

    client.cookies.clear()
    login_account(client, "seconduser")

    response = client.get("/reports/calculations")
    assert response.status_code == 200
    assert response.json()["total_calculations"] == 0

    save_calculation(client, 10, 5, "multiply")

    report = client.get("/reports/calculations").json()
    assert report["total_calculations"] == 1
    assert report["average_result"] == 50
