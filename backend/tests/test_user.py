import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

USERS_URL = "/api/v1/users"
USER_DATA = {"name": "Ivan ", "age": 19, "male": True}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("DB_ADDR", "localhost")
    monkeypatch.setenv("DB_USER", "test")
    monkeypatch.setenv("DB_PASSWORD", "test")
    monkeypatch.setenv("DB_PORT", "5432")
    monkeypatch.setenv("DB_NAME", "test")

    from user_backend.__main__ import app
    from user_backend.db import session
    from user_backend.models.base import Base

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    try:
        Base.metadata.create_all(engine)
        monkeypatch.setattr(
            session, "_session", sessionmaker(bind=engine, autoflush=False)
        )
        with TestClient(app) as test_client:
            yield test_client
    finally:
        engine.dispose()


@pytest.fixture
def existing_user(client):
    response = client.post(f"{USERS_URL}/", json=USER_DATA)
    assert response.status_code == 201
    user_id = response.json()
    return {"id": user_id, **USER_DATA}


def test_create_user_uses_default_male(client):
    response = client.post(f"{USERS_URL}/", json={"name": "Petr Petrov", "age": 28})
    assert response.status_code == 201
    user_id = response.json()
    assert type(user_id) == int

    response = client.get(f"{USERS_URL}/{user_id}")
    assert response.status_code == 200
    assert response.json() == {
        "id": user_id,
        "name": "Petr Petrov",
        "age": 28,
        "male": True,
    }


def test_get_existing_user(client, existing_user):
    response = client.get(f"{USERS_URL}/{existing_user['id']}")
    assert response.status_code == 200
    assert response.json() == existing_user


def test_list_users(client, existing_user):
    response = client.get(f"{USERS_URL}/")
    assert response.status_code == 200
    assert response.json() == [existing_user]


def test_get_nonexistent_user(client):
    response = client.get(f"{USERS_URL}/1")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_create_user_without_age(client):
    response = client.post(f"{USERS_URL}/", json={"name": "Ivan Ivanov"})
    assert response.status_code == 422


def test_update_user_name(client, existing_user):
    url = f"{USERS_URL}/{existing_user['id']}"
    response = client.put(url, json={"name": "Vano"})
    assert response.status_code == 204

    response = client.get(url)
    assert response.status_code == 200
    assert response.json() == {**existing_user, "name": "Vano"}


def test_delete_user(client, existing_user):
    user_id = existing_user["id"]
    response = client.delete(USERS_URL, params={"user_id": user_id})
    assert response.status_code == 204

    response = client.get(f"{USERS_URL}/{user_id}")
    assert response.status_code == 404
