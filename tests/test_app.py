import re

import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(tmp_path / "tasks.sqlite3")
    app.config["TESTING"] = True
    return app.test_client()


def post(client, path, **fields):
    page = client.get("/").text
    token = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
    return client.post(path, data={"csrf_token": token, **fields})


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert 'id="total">0<' in response.text


def test_create_task(client):
    assert client.post("/tasks", data={"title": "Missing token"}).status_code == 400
    assert post(client, "/tasks", title="  ").status_code == 400
    assert post(client, "/tasks", title="  Review <pipeline>  ").status_code == 303
    page = client.get("/").text
    assert "Review &lt;pipeline&gt;" in page
    assert 'id="pending">1<' in page


def test_complete_task(client):
    post(client, "/tasks", title="Review pipeline")
    assert post(client, "/tasks/1/complete").status_code == 303
    page = client.get("/").text
    assert 'id="completed">1<' in page
    assert 'id="pending">0<' in page


def test_delete_task(client):
    post(client, "/tasks", title="Review pipeline")
    assert post(client, "/tasks/1/delete").status_code == 303
    page = client.get("/").text
    assert "Review pipeline" not in page
    assert 'id="total">0<' in page


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}
