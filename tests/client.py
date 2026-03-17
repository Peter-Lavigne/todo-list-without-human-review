import json
import os
from typing import Any

import httpx

URL = os.environ.get("TODO_LIST_URL", "http://localhost:8080")

client = httpx.Client(base_url=URL)


def create(description: str) -> dict[str, Any]:
    response = client.post(
        "/todos",
        content=json.dumps({"description": description}),
        headers={"content-type": "application/json"},
    )
    response.raise_for_status()
    return response.json()


def list_all() -> list[dict[str, Any]]:
    response = client.get("/todos")
    response.raise_for_status()
    return response.json()


def delete(todo_id: int) -> None:
    response = client.delete(f"/todos/{todo_id}")
    response.raise_for_status()
