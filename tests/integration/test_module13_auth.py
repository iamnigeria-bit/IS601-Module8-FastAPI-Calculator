"""Module 13: JWT authentication integration tests."""

import secrets
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from app.database import Base
from app.routes import get_db
from app.security import (
    create_access_token,
    decode_access_token,
    get_secret_key,
)


@pytest.fixture
def auth_client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", secrets.token_hex(32))

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    def override_db():
        with Session() as db:
            yield db

    monkeypatch.setitem(
        app.dependency_overrides, get_db, override_db
    )

    client = TestClient(app)

    yield client

    client.close()
    engine.dispose()


def test_jwt_valid(auth_client):
    token = create_access_token(1)
    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert payload["exp"] - payload["iat"] == 1800


def test_jwt_expired(auth_client):
    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "1",
            "iat": now - timedelta(hours=1),
            "exp": now - timedelta(minutes=30),
        },
        get_secret_key(),
        algorithm="HS256",
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)

    response = auth_client.get(
        "/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_jwt_tampered(auth_client):
    token = create_access_token(1)
    header, payload, signature = token.split(".")

    replacement = "A" if signature[0] != "A" else "B"
    tampered = f"{header}.{payload}.{replacement}{signature[1:]}"

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(tampered)


def test_jwt_missing_secret(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError):
        get_secret_key()


def test_jwt_invalid_secret(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "short")

    with pytest.raises(RuntimeError):
        get_secret_key()


def test_unauthorized_profile(auth_client):
    response = auth_client.get("/me")
    assert response.status_code == 401


def test_invalid_token(auth_client):
    response = auth_client.get(
        "/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_nonexistent_user(auth_client):
    token = create_access_token(999999)

    response = auth_client.get(
        "/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_registration_and_login(auth_client):
    user = {
        "username": "securitytest",
        "email": "security@example.com",
        "password": "SecurePass123!",
    }

    response = auth_client.post("/register", json=user)
    assert response.status_code == 201
    assert "password_hash" not in response.json()

    response = auth_client.post("/login", json={
        "email": user["email"],
        "password": user["password"],
    })

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "httponly" in response.headers["set-cookie"].lower()

    response = auth_client.get("/me")

    assert response.status_code == 200
    assert response.json()["email"] == user["email"]


def test_invalid_login(auth_client):
    response = auth_client.post("/login", json={
        "email": "unknown@example.com",
        "password": "WrongPassword!",
    })

    assert response.status_code == 401
