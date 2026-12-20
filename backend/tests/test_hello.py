from .test_user import USERS_URL, client


def test_get_hello(client):
    response = client.get(f"{USERS_URL}/hello")

    assert response.status_code == 200
    assert response.json() == {"detail": "hello"}
