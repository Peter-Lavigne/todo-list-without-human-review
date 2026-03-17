from fastapi import FastAPI
from pydantic import BaseModel

from todo_list.todo_list import (
    create_todo_implementation,
    delete_todo_implementation,
    list_todos_implementation,
)
from todo_list.todo_list_types import TodoResponse

app = FastAPI()


class CreateRequest(BaseModel):
    description: str


@app.post("/todos", status_code=201)
def create_api(request: CreateRequest) -> TodoResponse:
    return create_todo_implementation(request.description)


@app.get("/todos")
def list_todos_api() -> list[TodoResponse]:
    return list_todos_implementation()


@app.delete("/todos/{todo_id}", status_code=204)
def delete_api(todo_id: int) -> None:
    delete_todo_implementation(todo_id)
