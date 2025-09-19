import pytest
from fastapi import HTTPException

from to_do_list.main import create_task, update_task, delete_task, get_tasks
from to_do_list.models import tasks, get_next_id
from to_do_list.schemas import Task, TaskCreate, TaskUpdate


@pytest.fixture(autouse=True)
def clear_tasks():
    """Fixture to clear tasks before and after each test."""
    tasks.clear()
    yield
    tasks.clear()


class TestGetNextId:
    def test_get_next_id_empty_list(self):
        """Test get_next_id with empty tasks list."""
        assert get_next_id() == 1

    def test_get_next_id_with_tasks(self):
        """Test get_next_id with existing tasks."""
        tasks.extend([
            Task(id=1, title="Task 1"),
            Task(id=5, title="Task 5"),
            Task(id=3, title="Task 3"),
        ])
        assert get_next_id() == 6


class TestGetTasks:
    def test_get_tasks_empty(self):
        """Test get_tasks returns empty list."""
        result = get_tasks()
        assert result == []

    def test_get_tasks_with_data(self):
        """Test get_tasks returns all tasks."""
        tasks.extend([
            Task(id=1, title="Task 1", description="Desc 1", completed=False),
            Task(id=2, title="Task 2", description="Desc 2", completed=True),
        ])

        result = get_tasks()
        assert len(result) == 2
        assert result[0].id == 1
        assert result[1].id == 2


class TestCreateTask:
    def test_create_task_unit(self):
        """Test create_task function in isolation."""
        task_data = TaskCreate(title="Test Task", description="Test desc")

        result = create_task(task_data)

        assert result.id == 1
        assert result.title == "Test Task"
        assert result.description == "Test desc"
        assert result.completed is False

        assert len(tasks) == 1
        assert tasks[0].title == "Test Task"

    def test_create_task_sequential_ids(self):
        """Test that sequential tasks get proper IDs."""
        task1 = TaskCreate(title="Task 1")
        task2 = TaskCreate(title="Task 2")

        result1 = create_task(task1)
        result2 = create_task(task2)

        assert result1.id == 1
        assert result2.id == 2


class TestUpdateTask:
    def test_update_task_success(self):
        """Test successful task update."""
        tasks.extend([
            Task(id=1, title="Original", description="Original desc", completed=False),
            Task(id=2, title="Another", description="Another desc", completed=True),
        ])

        update_data = TaskUpdate(title="Updated Title", completed=True)
        result = update_task(1, update_data)

        assert result.id == 1
        assert result.title == "Updated Title"
        assert result.description == "Original desc"
        assert result.completed is True

        updated_task = next(task for task in tasks if task.id == 1)
        assert updated_task.title == "Updated Title"
        assert updated_task.description == "Original desc"
        assert updated_task.completed is True

    def test_update_task_partial_update(self):
        """Test updating only some fields."""
        tasks.append(Task(id=1, title="Original", description="Original desc", completed=False))

        update_data = TaskUpdate(completed=True)
        result = update_task(1, update_data)

        assert result.title == "Original"
        assert result.description == "Original desc"
        assert result.completed is True

    def test_update_task_not_found(self):
        """Test update_task raises HTTPException for non-existent task."""
        update_data = TaskUpdate(title="Updated")

        with pytest.raises(HTTPException) as exc_info:
            update_task(999, update_data)

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "Task not found"


class TestDeleteTask:
    def test_delete_task_success(self):
        """Test successful task deletion."""
        tasks.extend([
            Task(id=1, title="Task 1"),
            Task(id=2, title="Task 2"),
            Task(id=3, title="Task 3"),
        ])

        result = delete_task(2)

        assert result == {"detail": "Task deleted"}
        assert len(tasks) == 2
        assert not any(task.id == 2 for task in tasks)
        assert any(task.id == 1 for task in tasks)
        assert any(task.id == 3 for task in tasks)

    def test_delete_task_first_item(self):
        """Test deleting the first task in the list."""
        tasks.extend([
            Task(id=1, title="First"),
            Task(id=2, title="Second"),
        ])

        result = delete_task(1)

        assert result == {"detail": "Task deleted"}
        assert len(tasks) == 1
        assert tasks[0].id == 2

    def test_delete_task_not_found(self):
        """Test delete_task raises HTTPException for non-existent task."""
        with pytest.raises(HTTPException) as exc_info:
            delete_task(999)

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "Task not found"
