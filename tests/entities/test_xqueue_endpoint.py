# pylint: disable=missing-function-docstring
import pytest

from xqueue_watcher.entities import XQueueEndpoints


@pytest.mark.parametrize(
    ("server", "expected"),
    [
        ("http://xqueue.local.overhang.io/", "{}xqueue/{}/"),
        ("http://xqueue.local.overhang.io", "{}/xqueue/{}/"),
    ],
)
def test_xqueue_endpoints(server: str, expected: str) -> None:  # noqa
    xqueue_urls = XQueueEndpoints(server)

    assert xqueue_urls.login == expected.format(server, "login")
    assert xqueue_urls.logout == expected.format(server, "logout")
    assert xqueue_urls.status == expected.format(server, "status")

    assert xqueue_urls.get_queuelen == expected.format(server, "get_queuelen")
    assert xqueue_urls.get_submission == expected.format(server, "get_submission")
    assert xqueue_urls.put_result == expected.format(server, "put_result")
