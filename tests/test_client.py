# pylint: disable=redefined-outer-name

import json
from unittest.mock import MagicMock

import pytest
from pytest_mock import MockerFixture

import requests
from pydantic import ValidationError
from requests import Session

from xqueue_watcher.client import XQueueClient
from xqueue_watcher.entities import XQueueEndpoints


@pytest.fixture()
def endpoints() -> XQueueEndpoints:
    return XQueueEndpoints("http://randomhost/xqueue/")


@pytest.fixture()
def client() -> XQueueClient:
    return XQueueClient()


@pytest.fixture()
def mock_session_request(mocker: MockerFixture) -> MagicMock:
    mocked = mocker.patch.object(Session, "request")
    return mocked


@pytest.mark.parametrize(
    ("username", "password", "expected"),
    [("user1", "secret", True), ("user2", "secret2", False)],
)
def test_login_ok(
    mock_session_request: MagicMock,
    client: XQueueClient,
    endpoints: XQueueEndpoints,
    username: str,
    password: str,
    expected: bool,
) -> None:
    mock_session_request.return_value.content = (
        '{"return_code": ' + str(0 if expected else 1) + ',"content": "login info"}'
    )

    success = client.login(endpoints.login, username, password)

    mock_session_request.assert_called_once_with(
        "POST",
        endpoints.login,
        params=None,
        data={"username": username, "password": password},
        timeout=10.0,
    )

    assert success == expected


def test_login_failed_with_connection_error(
    endpoints: XQueueEndpoints,
    client: XQueueClient,
) -> None:
    assert not client.login(endpoints.login, "", "")


def test_get_submission_ok(
    mock_session_request: MagicMock,
    endpoints: XQueueEndpoints,
    client: XQueueClient,
) -> None:
    mock_session_request.return_value.content = json.dumps(
        {
            "return_code": 0,
            "content": json.dumps(
                {
                    "xqueue_header": "header",
                    "xqueue_files": "files",
                    "xqueue_body": "body",
                },
            ),
        },
    )

    queue_name = "test_queue"
    submission = client.get_submission(endpoints.get_submission, queue_name)

    mock_session_request.assert_called_once_with(
        "GET",
        endpoints.get_submission,
        params={"queue_name": queue_name},
        data=None,
        timeout=10.0,
    )
    assert submission is not None
    assert submission.xqueue_header == "header"
    assert submission.xqueue_files == "files"
    assert submission.xqueue_body == "body"


def test_get_submission_empty_queue(
    mock_session_request: MagicMock,
    endpoints: XQueueEndpoints,
    client: XQueueClient,
) -> None:
    mock_session_request.return_value.content = json.dumps(
        {
            "return_code": 1,
            "content": "Queue empty",
        },
    )

    submission = client.get_submission(endpoints.get_submission, "test_queue")

    assert submission is None


def test_get_submission_failed_with_connection_error(
    endpoints: XQueueEndpoints,
    client: XQueueClient,
) -> None:
    with pytest.raises(requests.ConnectionError):
        client.get_submission(endpoints.get_submission, "test_queue")


def test_get_submission_failed_when_not_login(
    mock_session_request: MagicMock,
    endpoints: XQueueEndpoints,
    client: XQueueClient,
) -> None:
    mock_session_request.return_value.content = json.dumps(
        {
            "return_code": 1,
            "content": "login_required",
        },
    )

    with pytest.raises(AssertionError):
        client.get_submission(endpoints.get_submission, "test_queue")


def test_get_submission_failed_to_parse(
    mock_session_request: MagicMock,
    endpoints: XQueueEndpoints,
    client: XQueueClient,
) -> None:
    mock_session_request.return_value.content = '{"return_code": 0, "content": ""}'

    with pytest.raises(ValidationError):
        client.get_submission(endpoints.get_submission, "test_queue")


def test_put_result_without_exception(
    mock_session_request: MagicMock,
    endpoints: XQueueEndpoints,
    client: XQueueClient,
) -> None:
    mock_session_request.return_value.content = (
        '{"return_code": 0, "content":  "content"}'
    )

    xqueue_header = "header"
    grade_result = "grade result"
    client.put_result(endpoints.put_result, xqueue_header, grade_result)

    mock_session_request.assert_called_once_with(
        "POST",
        endpoints.put_result,
        params=None,
        data={"xqueue_header": xqueue_header, "xqueue_body": grade_result},
        timeout=10.0,
    )


def test_put_result_failed_with_connection_error(
    endpoints: XQueueEndpoints,
    client: XQueueClient,
) -> None:
    with pytest.raises(requests.ConnectionError):
        client.put_result(endpoints.put_result, "header", "grade result")
