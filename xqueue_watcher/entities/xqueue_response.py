# pylint: disable=missing-class-docstring
from pydantic import BaseModel


class XQueueResponse(BaseModel):  # noqa
    return_code: int
    content: str


class XQueueSubmissionContent(BaseModel):  # noqa
    xqueue_header: str
    xqueue_files: str
    xqueue_body: str


class XQueueSubmissionHeader(BaseModel):  # noqa
    submission_id: int
    submission_key: str


class XQueueSubmissionBody(BaseModel):  # noqa
    student_info: str
    student_response: str
    grader_payload: str
