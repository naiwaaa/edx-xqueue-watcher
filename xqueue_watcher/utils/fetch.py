from typing import Dict, Optional

from requests import Session

from xqueue_watcher.entities import XQueueResponse

OptionalStrDict = Optional[Dict[str, str]]


def get(
    session: Session,
    endpoint: str,
    params: OptionalStrDict = None,
    data: OptionalStrDict = None,
    timeout: float = 10.0,
) -> XQueueResponse:
    """GET method."""
    return _fetch(session, "GET", endpoint, params=params, data=data, timeout=timeout)


def post(
    session: Session,
    endpoint: str,
    params: OptionalStrDict = None,
    data: OptionalStrDict = None,
    timeout: float = 10.0,
) -> XQueueResponse:
    """POST method."""
    return _fetch(session, "POST", endpoint, params=params, data=data, timeout=timeout)


def _fetch(
    session: Session,
    method: str,
    endpoint: str,
    params: OptionalStrDict,
    data: OptionalStrDict,
    timeout: float,
) -> XQueueResponse:
    response = session.request(
        method,
        endpoint,
        params=params,
        data=data,
        timeout=timeout,
    )

    response.raise_for_status()

    parsed_response = XQueueResponse.parse_raw(response.content)

    if parsed_response.return_code != 0:
        raise AssertionError(f"return_code != 0. {parsed_response.content}")

    return parsed_response
