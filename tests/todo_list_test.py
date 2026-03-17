from contextlib import suppress
from http.client import UNPROCESSABLE_CONTENT

import httpx
import psycopg
import pytest
from conftest import assert_completes_within_100ms, holdout
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.client import create, delete, list_all

valid_text = st.text(
    min_size=1,
    max_size=1000,
    alphabet=st.characters(
        blacklist_categories=["Cs"],  # Surrogate characters
        blacklist_characters=["\x00"],  # Null character
    ),
)


@holdout(description="Buy milk")
def test_create_writes_to_database(description: str) -> None:
    todo = create(description)

    with psycopg.connect(
        "postgresql://todo_app:app_password@localhost:5432/todos",
    ) as conn:
        row = next(iter(conn.execute("SELECT id, description FROM todos WHERE id = %s", (todo["id"],))))
    assert row[0] == todo["id"]
    assert row[1] == description


def test_create_errors_for_null_character() -> None:
    with pytest.raises(httpx.HTTPStatusError) as exc_info:
        create("Null char \x00 in description")

    assert exc_info.value.response.status_code == UNPROCESSABLE_CONTENT


def test_create_errors_for_empty_description() -> None:
    with pytest.raises(httpx.HTTPStatusError) as exc_info:
        create("")

    assert exc_info.value.response.status_code == UNPROCESSABLE_CONTENT


@holdout(surrogate_codepoint=0xDC80)
def test_create_errors_for_surrogate_character(surrogate_codepoint: int) -> None:
    with pytest.raises(httpx.HTTPStatusError) as exc_info:
        create(chr(surrogate_codepoint))

    assert exc_info.value.response.status_code == UNPROCESSABLE_CONTENT


@holdout(description1="Walk the dog", description2="Go to the gym")
def test_list(description1: str, description2: str) -> None:
    todo1 = create(description1)
    todo2 = create(description2)

    todos = list_all()

    expected_count = 2
    assert len(todos) == expected_count
    assert {"id": todo1["id"], "description": description1} in todos
    assert {"id": todo2["id"], "description": description2} in todos


@holdout(description="Read a book")
def test_delete(description: str) -> None:
    preexisting_todo = create("Preexisting todo")
    todo = create(description)

    delete(todo["id"])

    todos = list_all()
    assert len(todos) == 1
    assert todos[0] == {"id": preexisting_todo["id"], "description": "Preexisting todo"}


@settings(max_examples=10, deadline=2000)
@given(description=st.text())
def test_create_completes_within_100ms(description: str) -> None:
    with assert_completes_within_100ms(), suppress(httpx.HTTPStatusError):
        create(description)


@settings(max_examples=10, deadline=2000)
@given(description=valid_text)
def test_create_returns_ok_for_valid_input(description: str) -> None:
    create(description)  # Does not error


@settings(max_examples=10, deadline=2000)
@given(count=st.integers(min_value=1, max_value=100), description=valid_text)
def test_list_completes_within_100ms(count: int, description: str) -> None:
    for _ in range(count):
        create(description)

    with assert_completes_within_100ms():
        list_all()


@settings(max_examples=10, deadline=2000)
@given(count=st.integers(min_value=1, max_value=100), description=valid_text)
def test_list_returns_ok_for_valid_input(count: int, description: str) -> None:
    for _ in range(count):
        create(description)

    list_all()  # Does not error


@settings(max_examples=10, deadline=2000)
@given(description=valid_text)
def test_delete_completes_within_100ms(description: str) -> None:
    todo = create(description)

    with assert_completes_within_100ms():
        delete(todo["id"])


@settings(max_examples=10, deadline=2000)
@given(description=valid_text)
def test_delete_returns_ok_for_valid_input(description: str) -> None:
    todo = create(description)

    delete(todo["id"])  # Does not error
