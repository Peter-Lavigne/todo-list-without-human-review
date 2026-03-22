import os

import psycopg
from fastapi import HTTPException

from todo_list.todo_list_types import TodoResponse

_DATABASE_URL = os.environ["DATABASE_URL"]


def create_todo_implementation(description: str) -> TodoResponse:
    if not description:
        raise HTTPException(status_code=422)
    if "\x00" in description:
        raise HTTPException(status_code=422)
    if any("\ud800" <= c <= "\udfff" for c in description):
        raise HTTPException(status_code=422)
    with psycopg.connect(_DATABASE_URL) as conn:
        rows = conn.execute(
            "INSERT INTO todos (description) VALUES (%s) RETURNING id, description",
            (description,),
        ).fetchall()
    return TodoResponse(id=rows[0][0], description=rows[0][1])


def list_todos_implementation() -> list[TodoResponse]:
    with psycopg.connect(_DATABASE_URL) as conn:
        rows = conn.execute("SELECT id, description FROM todos").fetchall()
    return [TodoResponse(id=row[0], description=row[1]) for row in rows]


def delete_todo_implementation(todo_id: int) -> None:
    with psycopg.connect(_DATABASE_URL) as conn:
        conn.execute("DELETE FROM todos WHERE id = %s", (todo_id,))
