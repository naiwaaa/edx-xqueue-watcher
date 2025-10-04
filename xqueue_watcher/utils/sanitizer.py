from html_sanitizer import Sanitizer  # type: ignore
from html_sanitizer.sanitizer import (  # type: ignore
    tag_replacer,
    italic_span_to_em,
    bold_span_to_strong,
    target_blank_noopener,
)

sanitizer = Sanitizer(
    {
        "tags": {
            # content sectioning
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            # text content
            "hr",
            "ul",
            "li",
            "ol",
            "p",
            # inline text semantics
            "a",
            "br",
            "strong",
            "b",
            "em",
            "i",
            "sub",
            "sup",
        },
        "attributes": {"a": ("href", "name", "target", "rel")},
        "empty": {"hr", "br"},
        "separate": {"a", "p"},
        "whitespace": {"br"},
        "keep_typographic_whitespace": False,
        "add_nofollow": True,
        "autolink": False,
        "element_preprocessors": [
            # convert span elements into em/strong if a matching style rule
            # has been found. strong has precedence, strong & em at the same
            # time is not supported
            bold_span_to_strong,
            italic_span_to_em,
            tag_replacer("b", "strong"),
            tag_replacer("i", "em"),
            tag_replacer("h1", "p"),
            tag_replacer("h2", "p"),
            tag_replacer("h3", "p"),
            tag_replacer("h4", "p"),
            tag_replacer("h5", "p"),
            tag_replacer("h6", "p"),
            tag_replacer("form", "p"),
            target_blank_noopener,
        ],
    },
)


def sanitize(html: str) -> str:
    return sanitizer.sanitize(html)  # type: ignore
