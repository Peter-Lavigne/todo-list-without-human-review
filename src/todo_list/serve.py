import uvicorn


def main() -> None:
    uvicorn.run("todo_list.server:app", host="0.0.0.0", port=8080)  # noqa: S104 - intentional for a containerized server
