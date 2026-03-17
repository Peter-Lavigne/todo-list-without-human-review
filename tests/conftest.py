import functools
import os
import subprocess
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import Any, TypeVar

import httpx
import psycopg
import pytest

PORT = 8080
POSTGRES_DB_URL = "postgresql://postgres:postgres@localhost:5432/todos"


@pytest.fixture(scope="session", autouse=True)
def compose_stack() -> Generator[None, None, None]:
    cmd = ["docker", "compose", "up", "-d", "--wait"]
    if not os.environ.get("TODO_LIST_SOURCE"):
        cmd.append("--build")
    subprocess.run(cmd, check=True)

    deadline = time.monotonic() + 30.0
    while time.monotonic() < deadline:
        try:
            httpx.get(f"http://localhost:{PORT}/todos", timeout=0.5)
            break
        except httpx.TransportError:
            time.sleep(0.1)

    yield

    subprocess.run(["docker", "compose", "down", "-v"], check=False)


F = TypeVar("F", bound=Callable[..., None])


def holdout(**kwargs: Any) -> Callable[[F], F]:  # noqa: ANN401
    def decorator(func: F) -> F:
        test_name = func.__name__
        decorated: Callable[..., None] = func

        for key, val in reversed(list(kwargs.items())):
            env_key = f"HOLDOUT__{test_name}__{key}"
            holdout_val = os.environ.get(env_key)
            values: list[Any] = (
                [type(val)(holdout_val)] if holdout_val is not None else [val]
            )
            decorated = pytest.mark.parametrize(key, values)(decorated)

        @functools.wraps(func)
        def wrapper(*args: object, **kw: object) -> None:
            return decorated(*args, **kw)

        return wrapper  # type: ignore[return-value]

    return decorator


@pytest.fixture(autouse=True)
def reset_database() -> None:
    with psycopg.connect(POSTGRES_DB_URL, autocommit=True) as conn:
        conn.execute("TRUNCATE todos RESTART IDENTITY")


@contextmanager
def assert_completes_within_100ms() -> Generator[None]:
    start_time = time.time()

    yield

    end_time = time.time()
    milliseconds = (end_time - start_time) * 1000
    upper_limit_ms = 100
    assert milliseconds < upper_limit_ms, f"Operations took {milliseconds}ms"
