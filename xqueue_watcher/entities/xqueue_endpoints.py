class XQueueEndpoints:
    """XQueue endpoints."""

    def __init__(self, server: str):
        self.server = server

        # general
        self.login = urljoin(server, "xqueue", "login")
        self.logout = urljoin(server, "xqueue", "logout")
        self.status = urljoin(server, "xqueue", "status")

        # pulling endpoints
        self.get_queuelen = urljoin(server, "xqueue", "get_queuelen")
        self.get_submission = urljoin(server, "xqueue", "get_submission")
        self.put_result = urljoin(server, "xqueue", "put_result")


def urljoin(*args: str) -> str:
    # XQueue endpoints must end with a "/"
    return "/".join(map(lambda x: str(x).strip("/"), args)) + "/"
