# pylint: disable=redefined-outer-name
import time
from pathlib import Path

import pytest
from pytest_mock import MockerFixture

from xqueue_watcher.app import App
from xqueue_watcher.client import XQueueClient
from xqueue_watcher.entities import (
    AppConfig,
    GradeResult,
    XQueueSubmissionContent,
)
from xqueue_watcher.grader_wrapper import GraderWrapper


@pytest.fixture()
def app(safe_grader: Path) -> App:
    return App(
        AppConfig(
            queue_name="random_queue",
            server="http://somerandomserver/",
            username="lms",
            password="lms",
            grader_root=safe_grader,
            retry_interval=5,
            pull_interval=5,
        ),
    )


def test_app_try_login(mocker: MockerFixture, app: App) -> None:
    mocked = mocker.patch.object(XQueueClient, "login")
    mocked.side_effect = iter([False, False, False, True])
    app.try_login()
    assert mocked.call_count == 4


def test_app_step_when_submission_empty(mocker: MockerFixture, app: App) -> None:
    mocked_get_submission = mocker.patch.object(XQueueClient, "get_submission")
    mocked_grader_wrapper = mocker.patch.object(GraderWrapper, "grade")
    mocked_put_result = mocker.patch.object(XQueueClient, "put_result")

    mocked_get_submission.return_value = None

    app.step()

    mocked_get_submission.assert_called_once()
    mocked_grader_wrapper.assert_not_called()
    mocked_put_result.assert_not_called()


def test_app_step_when_have_one_submission(mocker: MockerFixture, app: App) -> None:
    mocked_get_submission = mocker.patch.object(XQueueClient, "get_submission")
    mocked_grader_wrapper = mocker.patch.object(GraderWrapper, "grade")
    mocked_put_result = mocker.patch.object(XQueueClient, "put_result")

    mocked_get_submission.return_value = XQueueSubmissionContent.parse_raw(
        # pylint: disable=line-too-long
        '{"xqueue_header": "{\\"submission_id\\": 9, \\"submission_key\\": \\"17f8bf15869c1827a41fb4545ebf3b73\\"}", "xqueue_body": "{\\"student_response\\": \\"def sigmoid(x):\\\\r\\\\n    pass\\\\r\\\\n\\", \\"grader_payload\\": \\"\\\\n        {\\\\\\"problem\\\\\\": \\\\\\"sigmoid\\\\\\"}\\\\n      \\", \\"student_info\\": \\"{\\\\\\"submission_time\\\\\\": \\\\\\"20201031214958\\\\\\", \\\\\\"random_seed\\\\\\": 1, \\\\\\"anonymous_student_id\\\\\\": \\\\\\"20bb661ad76b225a3027c8fc373f5a34\\\\\\"}\\"}", "xqueue_files": "{}"}'  # noqa
    )

    mocked_grader_wrapper.return_value = GradeResult(
        correct=False,
        score=0.0,
        summary="",
        tests=[],
        errors=[],
    )

    app.step()

    mocked_get_submission.assert_called_once()
    mocked_grader_wrapper.assert_called_once()
    mocked_put_result.assert_called_once()


def test_app_step_lost_login_state(  # type: ignore
    monkeypatch,
    mocker: MockerFixture,
    app: App,
) -> None:
    def raise_error(*args):  # type: ignore
        raise AssertionError("login required")

    monkeypatch.setattr(XQueueClient, "get_submission", raise_error)
    mocked_try_login = mocker.patch.object(App, "try_login")

    app.step()

    mocked_try_login.assert_called_once()


def test_app_step_raise_exception(monkeypatch, app: App) -> None:  # type: ignore
    def raise_error(*args):  # type: ignore
        raise ValueError

    monkeypatch.setattr(XQueueClient, "get_submission", raise_error)

    app.step()


def test_app_run_forever(  # type: ignore
    monkeypatch,
    mocker: MockerFixture,
    app: App,
) -> None:
    def raise_error(*args):  # type: ignore
        raise AssertionError()

    mocked_try_login = mocker.patch.object(App, "try_login", return_value=True)
    monkeypatch.setattr(App, "step", raise_error)

    with pytest.raises(AssertionError):
        app.run()

    mocked_try_login.assert_called_once()


def test_app_run_with_interval(  # type: ignore
    monkeypatch,
    mocker: MockerFixture,
    app: App,
) -> None:
    def raise_error(*args):  # type: ignore
        raise TimeoutError()

    mocked_try_login = mocker.patch.object(App, "try_login", return_value=True)
    monkeypatch.setattr(time, "sleep", raise_error)

    with pytest.raises(TimeoutError):
        app.run()

    mocked_try_login.assert_called_once()
