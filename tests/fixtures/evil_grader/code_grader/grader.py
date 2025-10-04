import json
from pathlib import Path


# pylint: disable=unused-argument
def grade(student_submission_path: Path, grader_payload: str) -> str:
    return json.dumps(
        {
            "correct": False,
            "score": 0.0,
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
            "errors": [NotImplementedError.__name__],
        },
    )
