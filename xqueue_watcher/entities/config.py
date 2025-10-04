from typing import Optional

from pathlib import Path

from pydantic import BaseModel


# pylint: disable=missing-class-docstring
class AppConfig(BaseModel):  # noqa
    queue_name: str
    server: str
    username: str
    password: str
    grader_root: Path
    retry_interval: int
    pull_interval: int
    connections: Optional[int] = 1
    sentry_dsn: Optional[str] = ""
