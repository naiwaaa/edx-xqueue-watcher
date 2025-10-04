# type: ignore
# pylint: disable=redefined-outer-name

from pathlib import Path

import pytest

from pydantic import ValidationError

from xqueue_watcher.entities import AppConfig


@pytest.fixture()
def config():
    return {
        "queue_name": "",
        "server": "",
        "username": "",
        "password": "",
        "grader_root": Path(),
        "retry_interval": 1,
        "pull_interval": 1,
        "connections": 2,
        "sentry_dsn": "",
    }


def test_parse_app_config_ok(config) -> None:
    AppConfig(**config)


def test_parse_app_config_ok_with_default_value(config) -> None:
    del config["connections"]
    del config["sentry_dsn"]
    AppConfig(**config)


def test_parse_app_config_missing_field(config) -> None:
    del config["queue_name"]
    with pytest.raises(ValidationError):
        AppConfig(**config)
