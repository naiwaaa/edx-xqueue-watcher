import json
import time
import logging

from xqueue_watcher.client import XQueueClient
from xqueue_watcher.entities import (
    AppConfig,
    GradeResult,
    XQueueEndpoints,
    XQueueSubmissionBody,
)
from xqueue_watcher.renderers import EdxTemplate, GradeResultRenderer
from xqueue_watcher.grader_wrapper import GraderWrapper

log = logging.getLogger(__name__)


class App:
    """Application."""

    def __init__(self, app_config: AppConfig) -> None:
        self.config = app_config

        self.client = XQueueClient()
        self.endpoints = XQueueEndpoints(self.config.server)
        self.grader = GraderWrapper(self.config.grader_root)
        self.renderer = GradeResultRenderer(EdxTemplate())

    def run(self) -> None:
        """Run forever."""
        self.try_login()
        while True:
            self.step()
            time.sleep(self.config.pull_interval)

    def try_login(self) -> None:
        """Try login until successful."""
        num_tries = 0
        while not self.client.login(
            self.endpoints.login,
            self.config.username,
            self.config.password,
        ):
            time.sleep(self.config.retry_interval)
            num_tries += 1
            log.info(
                "Retrying log in to server: %s. Already tried %d times.",
                self.config.server,
                num_tries,
            )
        log.info("Logged in!")

    def step(self) -> None:
        """Try to retrieve submission and grade it at each step."""
        try:
            self._step()
        except Exception as ex:  # pylint: disable=broad-except
            log.error("Failed with exception: %r", ex)
            if isinstance(ex, AssertionError):
                self.try_login()

    def _step(self) -> None:
        submission = self.client.get_submission(
            self.endpoints.get_submission,
            self.config.queue_name,
        )

        if not submission:
            return

        submission_body = XQueueSubmissionBody.parse_raw(submission.xqueue_body)

        log.info("Submission: %r", submission_body)

        grade_result = self._grade_submission(
            submission_body.student_response,
            submission_body.grader_payload,
        )

        result = {
            "correct": grade_result.correct,
            "score": grade_result.score,
            "msg": self.renderer.render(grade_result),
        }

        log.info("Put result: %r", result)

        self.client.put_result(
            self.endpoints.put_result,
            submission.xqueue_header,
            json.dumps(result),
        )

    def _grade_submission(
        self,
        student_response: str,
        grader_payload: str,
    ) -> GradeResult:
        grade_result = self.grader.grade(student_response, grader_payload)
        return grade_result
