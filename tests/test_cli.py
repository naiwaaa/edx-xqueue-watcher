# pylint: disable=redefined-outer-name,protected-access
from pathlib import Path

import pytest
from pytest_mock import MockerFixture

from xqueue_watcher import cli
from xqueue_watcher.app import App
from xqueue_watcher.entities import AppConfig


@pytest.fixture()
def config_dir() -> Path:
    return Path(__file__).parent / "fixtures" / "config"


@pytest.fixture()
def _mock_app_config(monkeypatch, safe_grader: Path):  # type: ignore
    # pylint: disable=unused-argument
    def return_app_config(*args):  # type: ignore
        return AppConfig.parse_raw(
            "".join(
                [
                    '{"queue_name": "randomqueue",',
                    '"server": "http://somerandomhost/",',
                    '"username": "lms",',
                    '"password": "lms",',
                    f'"grader_root": "{safe_grader}",',
                    '"retry_interval": "0",',
                    '"pull_interval": "0"}',
                ],
            ),
        )

    monkeypatch.setattr(cli, "_config_app", return_app_config)


def test_cli_app_config_ok(config_dir: Path) -> None:
    cli._config_app(config_dir / "config.json")


def test_cli_app_config_file_not_found(config_dir: Path) -> None:
    with pytest.raises(FileNotFoundError):
        cli._config_app(config_dir / "random.json")


def test_cli_logging_config_ok(config_dir: Path) -> None:
    cli._config_logging(config_dir / "logging.json")


def test_cli_failed_to_import_grader(mocker: MockerFixture, config_dir: Path) -> None:
    mocker.patch("sys.argv", ["", str(config_dir)])
    with pytest.raises(ModuleNotFoundError):
        cli.main()


@pytest.mark.usefixtures("_mock_app_config")
def test_cli_app_run(
    mocker: MockerFixture,
    config_dir: Path,
) -> None:
    mocker.patch("sys.argv", ["", str(config_dir)])
    mocked = mocker.patch.object(App, "run", return_value=None)

    cli.main()
    mocked.assert_called_once()


@pytest.mark.usefixtures("_mock_app_config")
def test_cli_app_keyboard_interrupt(  # type: ignore
    monkeypatch,
    mocker: MockerFixture,
    config_dir: Path,
) -> None:
    # pylint: disable=unused-argument
    def raise_keyboard_interrupt(*args):  # type: ignore
        raise KeyboardInterrupt

    monkeypatch.setattr(App, "run", raise_keyboard_interrupt)
    mocker.patch("sys.argv", ["", str(config_dir)])

    cli.main()
