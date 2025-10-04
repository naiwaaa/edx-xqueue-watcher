import json

from xqueue_watcher.entities import (
    XQueueResponse,
    XQueueSubmissionBody,
    XQueueSubmissionHeader,
    XQueueSubmissionContent,
)


def test_parse_login_response() -> None:  # noqa
    login_response = """
    {
        "return_code": 0,
        "content": "Logged in"
    }
    """
    response = XQueueResponse.parse_raw(login_response)

    assert response.return_code == 0
    assert response.content == "Logged in"


def test_parse_submission_content() -> None:  # noqa
    # pylint: disable=line-too-long
    content = '{"xqueue_header": "{\\"submission_id\\": 9, \\"submission_key\\": \\"17f8bf15869c1827a41fb4545ebf3b73\\"}", "xqueue_body": "{\\"student_response\\": \\"def sigmoid(x):\\\\r\\\\n    pass\\\\r\\\\n\\", \\"grader_payload\\": \\"\\\\n        {\\\\\\"problem\\\\\\": \\\\\\"sigmoid\\\\\\"}\\\\n      \\", \\"student_info\\": \\"{\\\\\\"submission_time\\\\\\": \\\\\\"20201031214958\\\\\\", \\\\\\"random_seed\\\\\\": 1, \\\\\\"anonymous_student_id\\\\\\": \\\\\\"20bb661ad76b225a3027c8fc373f5a34\\\\\\"}\\"}", "xqueue_files": "{}"}'  # noqa

    submission = XQueueSubmissionContent.parse_raw(content)
    header = XQueueSubmissionHeader.parse_raw(submission.xqueue_header)
    body = XQueueSubmissionBody.parse_raw(submission.xqueue_body)

    assert header.submission_id == 9

    files = json.loads(submission.xqueue_files)
    assert len(files) == 0

    assert body.student_response == "def sigmoid(x):\r\n    pass\r\n"
