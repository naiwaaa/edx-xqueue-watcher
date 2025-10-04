# pylint: disable=redefined-outer-name
from typing import Any, Dict

import pytest

from pydantic.error_wrappers import ValidationError

from xqueue_watcher.entities import GradeResult


@pytest.fixture()
def result_from_grader() -> Dict[str, Any]:
    return {
        "correct": False,
        "score": 1 / 6,
        "summary": "Incorrect!",
        "tests": [
            (
                "short description",
                "long description",
                False,
                "expected output",
                "actual output",
            ),
        ],
        "errors": [],
    }


def test_parse_grade_result_ok(result_from_grader: Dict[str, Any]) -> None:
    GradeResult(**result_from_grader)


def test_parse_grade_result_missing_field(result_from_grader: Dict[str, Any]) -> None:
    del result_from_grader["correct"]
    with pytest.raises(ValidationError):
        GradeResult(**result_from_grader)
