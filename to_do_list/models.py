from typing import List
from schemas import Task


tasks: List[Task] = []


def get_next_id() -> int:
    if not tasks:
        return 1
    return max(task.id for task in tasks) + 1
