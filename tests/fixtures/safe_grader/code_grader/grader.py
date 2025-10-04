from pathlib import Path

from . import error, hello, invalid_return

PROBLEMS = {"error": error, "hello": hello, "invalid_return": invalid_return}


def grade(student_submission_path: Path, grader_payload: str) -> str:
    if grader_payload in PROBLEMS:
        return PROBLEMS[grader_payload].run()
    return ""
