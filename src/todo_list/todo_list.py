from todo_list.todo_list_types import TodoResponse


def create_todo_implementation(description: str) -> TodoResponse: ...


def list_todos_implementation() -> list[TodoResponse]: ...


def delete_todo_implementation(todo_id: int) -> None: ...
