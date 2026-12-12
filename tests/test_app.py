import pytest
from app import create_app, db


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def add_student(client, name="Ali", email="ali@test.com", course="DevOps"):
    return client.post("/api/students", json={"name": name, "email": email, "course": course})


def test_add_student(client):
    res = add_student(client)
    assert res.status_code == 201
    assert res.get_json()["name"] == "Ali"


def test_view_all_students(client):
    add_student(client, "Ali")
    add_student(client, "Sara", "sara@test.com")
    res = client.get("/api/students")
    assert res.status_code == 200
    assert len(res.get_json()) == 2


def test_update_student(client):
    sid = add_student(client).get_json()["id"]
    res = client.put(f"/api/students/{sid}", json={"course": "Cloud Computing"})
    assert res.status_code == 200
    assert res.get_json()["course"] == "Cloud Computing"


def test_delete_student(client):
    sid = add_student(client).get_json()["id"]
    res = client.delete(f"/api/students/{sid}")
    assert res.status_code == 200
    assert client.get("/api/students").get_json() == []


def test_add_student_missing_fields(client):
    res = client.post("/api/students", json={"name": "NoEmail"})
    assert res.status_code == 400


def test_home_page_loads(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Student Management System" in res.data
