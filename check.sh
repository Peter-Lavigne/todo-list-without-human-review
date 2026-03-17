#!/bin/bash
set -e

# If any file other than todo_list.py is changed, fail the check
changed_files=$(git diff --name-only)
if [[ -n "$changed_files" && "$changed_files" != "src/todo_list/todo_list.py" ]]; then
  echo "Error: Only src/todo_list/todo_list.py should be changed. Please revert any other changes. Changed files:"
  echo "$changed_files"
  exit 1
fi

# Linting. A different programming language may not need this check.
if grep -q "noqa" src/todo_list/todo_list.py; then
  echo "Error: Linting exclusions (noqa) are not allowed. Please remove any noqa comments."
  exit 1
fi
echo "Running linter..."
uv run ruff check
echo "Linting passed."

# Type-checking. A different programming language may not need this check.
if grep -q "type: ignore" src/todo_list/todo_list.py; then
  echo "Error: Type-checking exclusions (type: ignore) are not allowed. Please remove any type: ignore comments."
  exit 1
fi
if grep -q "cast(" src/todo_list/todo_list.py; then
  echo "Error: Use of cast() is not allowed. Please remove any cast() calls."
  exit 1
fi
uv run pyright

uv run pytest

uv run python mutation_testing.py

# Pass
echo "All check.sh checks passed."
