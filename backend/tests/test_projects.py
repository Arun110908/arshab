from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_projects_list_returns_twelve_projects():
    response = client.get("/api/projects")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 12
    assert all("tasks" in project for project in data)


def test_project_details_returns_task_checklist():
    response = client.get("/api/projects/python-expense-tracker")
    assert response.status_code == 200
    data = response.json()
    assert len(data["tasks"]) == 4
    assert data["progress"] == 0
    assert data["tasks"][0]["completed"] is False


def test_unknown_project_returns_404():
    assert client.get("/api/projects/unknown-project").status_code == 404


def test_project_task_completion_persists():
    slug = "python-expense-tracker"
    response = client.post(f"/api/projects/{slug}/tasks/1/complete")
    assert response.status_code == 200
    assert response.json()["progress"] == 25

    details = client.get(f"/api/projects/{slug}").json()
    assert details["tasks"][0]["completed"] is True
    assert details["completed_tasks"] == 1


def test_invalid_project_task_returns_404():
    response = client.post("/api/projects/python-expense-tracker/tasks/99/complete")
    assert response.status_code == 404
