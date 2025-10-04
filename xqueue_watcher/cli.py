import json
import logging
import argparse
import logging.config  # pylint: disable=ungrouped-imports
from pathlib import Path

from xqueue_watcher import __version__
from xqueue_watcher.app import App
from xqueue_watcher.entities import AppConfig


def main() -> None:
    """A XQueue pull client for Code Grader."""
    parser = _build_parser()
    args = parser.parse_args()

    config_dir = Path(args.config_dir)
    log = _config_logging(config_dir / "logging.json")
    app_config = _config_app(config_dir / "config.json")

    app = App(app_config)

    try:
        app.run()
    except KeyboardInterrupt:
        log.info("^C received. Exitting...")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="xqueue_watcher", description=main.__doc__)

    parser.add_argument(
        "config_dir",
        metavar="<config_dir>",
        type=str,
        help="config dir",
    )

    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="print version and exit",
    )

    return parser


def _config_app(file_path: Path) -> AppConfig:
    return AppConfig.parse_raw(file_path.read_text())


def _config_logging(file_path: Path) -> logging.Logger:
    with open(file_path) as config:
        logging.config.dictConfig(json.load(config))
        return logging.getLogger()
