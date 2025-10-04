# pylint: disable=redefined-outer-name
import sys
from pathlib import Path

import pytest

from xqueue_watcher.grader_wrapper import GraderWrapper


def test_safe_grader_sys_path(safe_grader: Path) -> None:
    GraderWrapper(safe_grader)
    GraderWrapper(safe_grader)
    assert len(sys.path) == 1


def test_safe_grader_wrapper_failed_to_import_grade_function() -> None:
    empty_grader_path = Path(__file__).parent / "fixtures" / "empty_grader"

    with pytest.raises(ImportError) as ex:
        GraderWrapper(empty_grader_path)

    assert "Failed" in str(ex)
    assert "import" in str(ex)
    assert "grade" in str(ex)
    assert "function" in str(ex)
    assert str(empty_grader_path) in str(ex)


def test_safe_grader_wrapper_problem_hello(safe_grader_wrapper: GraderWrapper) -> None:
    safe_grader_wrapper.grade("", "hello")


def test_safe_grader_wrapper_problem_return_error(
    safe_grader_wrapper: GraderWrapper,
) -> None:
    result = safe_grader_wrapper.grade("", "error")

    assert "course staff" in result.summary
    assert "discussion forums" in result.summary
    assert "grader error" in result.summary
    assert "Internal server error" in result.errors[0]
    assert "Failed" in result.errors[0]
    assert "run" in result.errors[0]
    assert "grader" in result.errors[0]


def test_safe_grader_wrapper_invalid_return_result(
    safe_grader_wrapper: GraderWrapper,
) -> None:
    result = safe_grader_wrapper.grade("", "invalid_return")

    assert "course staff" in result.summary
    assert "discussion forums" in result.summary
    assert "grader error" in result.summary
    assert "Internal server error" in result.errors[0]
    assert "Failed" in result.errors[0]
    assert "parse" in result.errors[0]
    assert "grader" in result.errors[0]


def test_safe_grader_wrapper_problem_not_found(
    safe_grader_wrapper: GraderWrapper,
) -> None:
    result = safe_grader_wrapper.grade("", "random_problem_name")

    assert "course staff" in result.summary
