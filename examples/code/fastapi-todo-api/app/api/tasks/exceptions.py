"""Exceptions of the tasks feature."""


class TaskNotFoundError(Exception):
    """There is no task with the given ID."""

    def __init__(self, task_id: int) -> None:
        super().__init__(f"Task with ID {task_id} not found")
        self.task_id = task_id
