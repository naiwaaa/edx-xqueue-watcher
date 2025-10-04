from typing import Optional

import logging

import requests

from xqueue_watcher.utils import fetch
from xqueue_watcher.entities import XQueueSubmissionContent

log = logging.getLogger(__name__)


class XQueueClient:
    """A pull client for XQueue."""

    def __init__(self) -> None:
        self.session = requests.session()

    def login(self, endpoint: str, username: str, password: str) -> bool:
        """Log in to XQueue server."""
        try:
            fetch.post(
                self.session,
                endpoint,
                data={"username": username, "password": password},
            )
        except Exception as ex:  # pylint: disable=broad-except
            log.error("Failed to log in, exception: %s", ex)
            return False

        return True

    def get_submission(
        self,
        endpoint: str,
        queue_name: str,
    ) -> Optional[XQueueSubmissionContent]:
        """Retrieve a submission from the queue."""
        try:
            response = fetch.get(
                self.session,
                endpoint,
                params={"queue_name": queue_name},
            )
        except Exception as ex:  # pylint: disable=broad-except
            if isinstance(ex, AssertionError) and "empty" in str(ex):
                return None
            log.error(
                "Failed to retrieve a submission from queue %s, exception: %s",
                queue_name,
                ex,
            )
            raise ex

        try:
            submission = XQueueSubmissionContent.parse_raw(response.content)
        except Exception as ex:  # pylint: disable=broad-except
            log.error("Failed to parse submission content, exception: %s", ex)
            raise ex

        return submission

    def put_result(self, endpoint: str, xqueue_header: str, grade_result: str) -> None:
        """Put grade result."""
        try:
            fetch.post(
                self.session,
                endpoint,
                data={
                    "xqueue_header": xqueue_header,
                    "xqueue_body": grade_result,
                },
            )
        except Exception as ex:  # pylint: disable=broad-except
            log.error("Failed to put result %r, exception: %r", xqueue_header, ex)
            raise ex
