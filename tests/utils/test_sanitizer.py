import pytest

from xqueue_watcher.utils import sanitizer


@pytest.mark.parametrize(
    ("html", "expected"),
    [
        ("<h1>title</h1>", "<p>title</p>"),
        ("<div>a</div>", "a"),
        ("<i>italic</i>", "<em>italic</em>"),
        ("<span style='font-weight:bold'>some text</span>", "<strong>some text</strong>"),
        ("some text</span>", "some text"),
        ("some     text", "some text"),
        ("<form>some input</form>", "<p>some input</p>"),
        ("<script>some script</script>", ""),
        ("<style>some style</style>", ""),
    ],
)
def test_sanitizer(html: str, expected: str) -> None:
    assert sanitizer.sanitize(html) == expected
