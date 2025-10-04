# pylint: disable=redefined-outer-name
from typing import Dict

import pytest

from pydantic import ValidationError

from xqueue_watcher.entities import StudentSubmission


@pytest.fixture()
def student_submission() -> Dict[str, str]:
    return {
        "student_response": "def sigmoid():\n    pass",
        "grader_payload": '{"problem": "sigmoid"}',
    }


def test_parse_student_submission_ok(student_submission: Dict[str, str]) -> None:
    StudentSubmission(**student_submission)


def test_parse_student_submission_missing_field(
    student_submission: Dict[str, str],
) -> None:
    del student_submission["grader_payload"]
    with pytest.raises(ValidationError):
        StudentSubmission(**student_submission)
