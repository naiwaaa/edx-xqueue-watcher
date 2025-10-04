from pydantic import BaseModel


# pylint: disable=missing-class-docstring
class StudentSubmission(BaseModel):  # noqa
    student_response: str
    grader_payload: str
