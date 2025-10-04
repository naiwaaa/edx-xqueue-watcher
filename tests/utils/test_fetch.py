# pylint: disable=redefined-outer-name
from unittest.mock import MagicMock

import pytest
from pytest_mock import MockerFixture

import requests
from requests import Session

from xqueue_watcher.utils import fetch


@pytest.fixture()
def mock_session_request(mocker: MockerFixture) -> MagicMock:
    mocked = mocker.patch.object(Session, "request")
    mocked.return_value.content = b'{"return_code": 0, "content": "response content"}'
    return mocked


@pytest.fixture()
def session() -> Session:
    return requests.session()


def test_fetch_get_ok(mock_session_request: MagicMock, session: Session) -> None:
    endpoint = "/login"
    params = None
    data = {"entry1": "value"}
    timeout = 5.0

    response = fetch.get(session, endpoint, params, data, timeout)

    mock_session_request.assert_called_once()

    assert response.return_code == 0


def test_fetch_post_ok(mock_session_request: MagicMock, session: Session) -> None:
    endpoint = "/login"
    params = {"param1": "value"}
    data = None
    timeout = 5.0

    response = fetch.post(session, endpoint, params, data, timeout)

    mock_session_request.assert_called_once()

    assert response.return_code == 0


def test_fetch_post_return_code_not_equal_zero(
    mock_session_request: MagicMock,
    session: Session,
) -> None:
    mock_session_request.return_value.content = (
        b'{"return_code": 1, "content": "login required"}'
    )

    endpoint = "/login"
    params = {"param1": "value"}
    data = {"entry1": "value"}
    timeout = 5.0

    with pytest.raises(AssertionError) as ex:
        fetch.post(session, endpoint, params, data, timeout)

    mock_session_request.assert_called_once()

    assert "login" in str(ex.value)


def test_fetch_get_connection_error(session: Session) -> None:
    endpoint = "http://somerandomhost/login"
    with pytest.raises(requests.exceptions.ConnectionError):
        fetch.get(session, endpoint, timeout=1.0)
