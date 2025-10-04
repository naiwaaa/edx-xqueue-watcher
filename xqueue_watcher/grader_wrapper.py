# pylint: disable=line-too-long
import sys
import time
import random
import logging
from pathlib import Path
from contextlib import contextmanager

from xqueue_watcher.entities import GradeResult

log = logging.getLogger(__name__)


CONTACT_STAFF_MESSAGE = "".join(
    [
        "Please reach out to course staff via discussion forums, "
        "to report a grader error.",
    ],
)


class GraderWrapper:
    """A wrapper for creator's grader."""

    def __init__(self, grader_root: Path):
        if str(grader_root) not in sys.path:
            sys.path.append(str(grader_root))

        # pylint: disable=import-outside-toplevel,import-error,no-name-in-module
        from code_grader import grader  # type: ignore

        self.grader = grader

        if "grade" not in dir(self.grader):
            raise ImportError(
                f"Failed to import code_grader.grade function from {grader_root}",
            )

    def grade(self, student_response: str, grader_payload: str) -> GradeResult:  # noqa
        """Grade student submission."""
        with _save_student_response_to_random_file(  # type: ignore
            student_response,
        ) as student_submission_path:
            try:
                raw_result = self.grader.grade(student_submission_path, grader_payload)
            except Exception as ex:  # pylint: disable=broad-except
                log.error(
                    "Failed to run grader on student submission code, code: %s, grader payload: %s, exception: %s",  # noqa
                    student_response,
                    grader_payload,
                    ex,
                )
                return _error_result("Internal server error: Failed to run the grader.")

            try:
                grade_result = GradeResult.parse_raw(raw_result)
            except Exception as ex:  # pylint: disable=broad-except
                log.error(
                    "Failed to parse returned result from grader, grader returned: %r, exception: %r",  # noqa
                    raw_result,
                    ex,
                )
                return _error_result(
                    "Internal server error: Failed to parse grade result returned by the grader."  # noqa
                )

            return grade_result


@contextmanager  # type: ignore
def _save_student_response_to_random_file(student_response: str) -> Path:
    random_filename = "".join(
        [
            str(random.random()).split(".")[-1],
            "_",
            f"{time.time():.6f}".split(".")[-1],
        ],
    )
    submission_path = Path("/tmp/") / f"{random_filename}.py"
    submission_path.write_text(student_response)

    try:
        yield submission_path
    finally:
        submission_path.unlink()


def _error_result(error: str) -> GradeResult:
    return GradeResult(
        correct=False,
        score=0.0,
        summary=CONTACT_STAFF_MESSAGE,
        tests=[],
        errors=[error],
    )
