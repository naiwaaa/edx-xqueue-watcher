from typing import List

from xqueue_watcher.utils import sanitizer
from xqueue_watcher.entities import GradeResult, IndividualTestCaseResult
from xqueue_watcher.renderers.edx_template import EdxTemplate


class GradeResultRenderer:
    """Render grade result to HTML."""

    def __init__(self, template: EdxTemplate) -> None:
        self.template = template

    def render(self, results: GradeResult) -> str:
        """Render to HTML."""
        tests = self._render_tests(results.tests)
        errors = self._render_errors(results.errors)

        return self.template.grade_result.format(
            **{"summary": results.summary, "errors": errors, "tests": tests},
        )

    def _render_tests(self, tests: List[IndividualTestCaseResult]) -> str:
        output = []
        for test in tests:
            template = (
                self.template.test_case_correct
                if test[2]
                else self.template.test_case_incorrect
            )
            output.append(
                template.format(
                    **{
                        "short-description": sanitizer.sanitize(test[0]),
                        "long-description": sanitizer.sanitize(test[1]),
                        "expected-output": sanitizer.sanitize(test[3]),
                        "actual-output": sanitizer.sanitize(test[4]),
                    },
                ),
            )

        return "\n".join(output)

    def _render_errors(self, errors: List[str]) -> str:
        output = []
        for error in errors:
            sanitized_error = sanitizer.sanitize(error)
            output.append(self.template.individual_error.format(sanitized_error))

        return self.template.errors.format(**{"error-list": "\n".join(output)})
