"""Integration tests for API endpoints."""

import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.main import app

URL = "/api/v1/tasks"


@pytest.fixture
def sample_task_data():
    """Sample task data for tests."""
    return {"title": "Test Task", "description": "Test Description"}


class TestRootEndpoint:
    """Tests for root endpoint."""

    def test_root(self, client):
        """Test root endpoint returns welcome message."""
        response = client.get("/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "message" in data
        assert "docs" in data


class TestGetTasks:
    """Tests for GET /api/v1/tasks endpoints."""

    def test_get_tasks_empty(self, client):
        """Test getting tasks when database is empty."""
        response = client.get(URL)

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"items": [], "total": 0, "skip": 0, "limit": 100}

    def test_get_tasks_with_data(self, client, sample_task_data):
        """Test getting tasks when database has data."""
        # Create tasks
        client.post(URL, json=sample_task_data)
        client.post(URL, json={"title": "Task 2"})

        response = client.get(URL)

        assert response.status_code == status.HTTP_200_OK
        tasks = response.json()["items"]
        assert len(tasks) == 2
        assert tasks[0]["title"] == sample_task_data["title"]

    def test_get_tasks_page(self, client):
        """Test skip and limit choose the page and total counts them all."""
        for title in ("a", "b", "c"):
            client.post(URL, json={"title": title})

        data = client.get(URL, params={"skip": 1, "limit": 1}).json()

        assert [task["title"] for task in data["items"]] == ["b"]
        assert (data["total"], data["skip"], data["limit"]) == (3, 1, 1)

    @pytest.mark.parametrize("params", [{"skip": -1}, {"limit": 0}, {"limit": 1001}])
    def test_get_tasks_rejects_invalid_page(self, client, params):
        """Test skip and limit out of range fail validation."""
        response = client.get(URL, params=params)

        assert response.status_code == 422

    def test_get_task_by_id(self, client, sample_task_data):
        """Test getting specific task by ID."""
        # Create task
        create_response = client.post(URL, json=sample_task_data)
        task_id = create_response.json()["id"]

        response = client.get(f"{URL}/{task_id}")

        assert response.status_code == status.HTTP_200_OK
        task = response.json()
        assert task["id"] == task_id
        assert task["title"] == sample_task_data["title"]

    def test_get_task_not_found(self, client):
        """Test getting non-existent task returns 404."""
        response = client.get(f"{URL}/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["detail"].lower()


class TestCreateTask:
    """Tests for POST /api/v1/tasks endpoint."""

    def test_create_task(self, client, sample_task_data):
        """Test creating a task."""
        response = client.post(URL, json=sample_task_data)

        assert response.status_code == status.HTTP_201_CREATED
        task = response.json()
        assert task["id"] == 1
        assert task["title"] == sample_task_data["title"]
        assert task["description"] == sample_task_data["description"]
        assert task["completed"] is False

    def test_create_task_without_description(self, client):
        """Test creating task without optional description."""
        response = client.post(URL, json={"title": "Simple Task"})

        assert response.status_code == status.HTTP_201_CREATED
        task = response.json()
        assert task["title"] == "Simple Task"
        assert task["description"] is None

    def test_create_task_validation_error(self, client):
        """Test creating task with invalid data fails validation."""
        response = client.post(URL, json={})

        assert response.status_code == 422


class TestUpdateTask:
    """Tests for PUT /api/v1/tasks/{id} endpoint."""

    def test_update_task(self, client, sample_task_data):
        """Test updating a task."""
        # Create task
        create_response = client.post(URL, json=sample_task_data)
        task_id = create_response.json()["id"]

        # Update task
        update_data = {
            "title": "Updated Title",
            "completed": True
        }
        response = client.put(f"{URL}/{task_id}", json=update_data)

        assert response.status_code == status.HTTP_200_OK
        task = response.json()
        assert task["title"] == "Updated Title"
        assert task["completed"] is True

    def test_update_task_replaces_every_field(self, client, sample_task_data):
        """Test PUT replaces the task: what is left out goes back to its default."""
        task_id = client.post(URL, json=sample_task_data).json()["id"]

        response = client.put(f"{URL}/{task_id}", json={"title": "Only title"})

        assert response.json() == {
            "id": task_id,
            "title": "Only title",
            "description": None,
            "completed": False,
        }

    def test_update_task_requires_title(self, client, sample_task_data):
        """Test PUT without title fails validation."""
        task_id = client.post(URL, json=sample_task_data).json()["id"]

        response = client.put(f"{URL}/{task_id}", json={"completed": True})

        assert response.status_code == 422

    def test_update_task_not_found(self, client):
        """Test updating non-existent task returns 404."""
        response = client.put(f"{URL}/999", json={"title": "Updated"})

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestDeleteTask:
    """Tests for DELETE /api/v1/tasks/{id} endpoint."""

    def test_delete_task(self, client, sample_task_data):
        """Test deleting a task."""
        # Create task
        create_response = client.post(URL, json=sample_task_data)
        task_id = create_response.json()["id"]

        # Delete task
        response = client.delete(f"{URL}/{task_id}")

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verify task is deleted
        get_response = client.get(f"{URL}/{task_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_task_not_found(self, client):
        """Test deleting non-existent task returns 404."""
        response = client.delete(f"{URL}/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestTransaction:
    """Tests for the transaction of the request."""

    @pytest.mark.usefixtures("client")
    def test_failed_commit_is_not_answered_as_success(self, monkeypatch):
        """Test the client gets an error, not a 201, if the commit fails."""

        async def broken_commit(_session):
            raise RuntimeError("disk full")

        monkeypatch.setattr("sqlalchemy.ext.asyncio.AsyncSession.commit", broken_commit)

        with TestClient(app, raise_server_exceptions=False) as tolerant_client:
            response = tolerant_client.post(URL, json={"title": "Lost task"})

        assert response.status_code == 500
