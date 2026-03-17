from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import cast

import libcst as cst
from libcst.metadata import CodeRange, MetadataWrapper, PositionProvider

TODO_LIST_PY = Path("src/todo_list/todo_list.py")


class _Collector(cst.CSTVisitor):
    METADATA_DEPENDENCIES = (PositionProvider,)

    def __init__(self) -> None:
        self.items: list[tuple[int, cst.SimpleStatementLine]] = []

    def visit_SimpleStatementLine(self, node: cst.SimpleStatementLine) -> None:
        if all(isinstance(stmt, (cst.Import, cst.ImportFrom)) for stmt in node.body):
            return
        if (
            len(node.body) == 1
            and isinstance(node.body[0], cst.Expr)
            and isinstance(node.body[0].value, cst.BaseString)
        ):
            return
        pos = cast("CodeRange", self.get_metadata(PositionProvider, node))
        self.items.append((pos.start.line, node))


class _Replacer(cst.CSTTransformer):
    def __init__(self, target: cst.SimpleStatementLine) -> None:
        self._target = target

    def leave_SimpleStatementLine(
        self,
        original_node: cst.SimpleStatementLine,
        updated_node: cst.SimpleStatementLine,
    ) -> cst.BaseStatement:
        if original_node is self._target:
            return updated_node.with_changes(body=[cst.Pass()])
        return updated_node


def _run_tests(todo_list_source: str) -> bool:
    result = subprocess.run(
        ["uv", "run", "pytest", "-x", "-q"],
        capture_output=True,
        check=False,
        env={**os.environ, "TODO_LIST_SOURCE": todo_list_source},
    )
    shutil.rmtree(".hypothesis/examples", ignore_errors=True)
    return result.returncode == 0


def main() -> None:
    source = TODO_LIST_PY.read_text()
    module = cst.parse_module(source)
    wrapper = MetadataWrapper(module, unsafe_skip_copy=True)

    collector = _Collector()
    wrapper.visit(collector)

    max_line_number_length = len(str(source.count("\n") + 1))

    for line_no, node in collector.items:
        mutated = module.visit(_Replacer(node)).code
        original_text = module.code_for_node(node).strip()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as tmp:
            tmp.write(mutated)
            tmp_path = tmp.name
        try:
            if _run_tests(tmp_path):
                print(f"{line_no:{max_line_number_length}}| {original_text}")
                print(
                    "Mutation testing violation found. Delete this line as it does not change any observed behavior.",
                )
                sys.exit(1)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    print("All mutation testing checks passed.")


if __name__ == "__main__":
    main()
