# pylint: disable=redefined-outer-name
import sys
import time
from pathlib import Path

import pytest

from xqueue_watcher.grader_wrapper import GraderWrapper


@pytest.fixture(autouse=True)
def _mock_sys(monkeypatch):  # type: ignore
    monkeypatch.setattr(sys, "path", [])
    sys.modules.pop("code_grader", None)
    sys.modules.pop("code_grader.grader", None)


@pytest.fixture(autouse=True)
def _mock_sleep(monkeypatch):  # type: ignore
    # pylint: disable=unused-argument
    def sleep(*args):  # type: ignore
        return None

    monkeypatch.setattr(time, "sleep", sleep)


@pytest.fixture()
def safe_grader() -> Path:
    return Path(__file__).parent / "fixtures" / "safe_grader"


@pytest.fixture()
def safe_grader_wrapper(safe_grader: Path) -> GraderWrapper:
    return GraderWrapper(safe_grader)
