# pylint: disable=redefined-outer-name,protected-access
import pytest

from xqueue_watcher.entities import GradeResult, IndividualTestCaseResult
from xqueue_watcher.renderers import EdxTemplate, GradeResultRenderer


@pytest.fixture()
def template() -> EdxTemplate:
    return EdxTemplate()


@pytest.fixture()
def renderer(template: EdxTemplate) -> GradeResultRenderer:
    return GradeResultRenderer(template)


@pytest.fixture()
def correct_test_case() -> IndividualTestCaseResult:
    return (
        "corrected test case",
        "long description for corrected test case",
        True,
        "expected output",
        "actual output",
    )


@pytest.fixture()
def incorrect_test_case() -> IndividualTestCaseResult:
    return (
        "failed test case",
        "long description for failed test case",
        False,
        "expected output",
        "actual output",
    )


def test_render_tests_ok(
    renderer: GradeResultRenderer,
    template: EdxTemplate,
    correct_test_case: IndividualTestCaseResult,
    incorrect_test_case: IndividualTestCaseResult,
) -> None:
    tests = [correct_test_case, incorrect_test_case]
    got = renderer._render_tests(tests)
    expected = "\n".join(
        [
            template.test_case_correct.format(
                **{
                    "short-description": tests[0][0],
                    "long-description": tests[0][1],
                    "expected-output": tests[0][3],
                    "actual-output": tests[0][4],
                },
            ),
            template.test_case_incorrect.format(
                **{
                    "short-description": tests[1][0],
                    "long-description": tests[1][1],
                    "expected-output": tests[1][3],
                    "actual-output": tests[1][4],
                },
            ),
        ],
    )
    assert got == expected


def test_render_errors_empty_list(
    renderer: GradeResultRenderer,
    template: EdxTemplate,
) -> None:
    assert renderer._render_errors([]) == template.errors.format(**{"error-list": ""})


def test_render_errors_one_element(
    renderer: GradeResultRenderer,
    template: EdxTemplate,
) -> None:
    assert renderer._render_errors(["first error"]) == template.errors.format(
        **{"error-list": template.individual_error.format("first error")},
    )


def test_render_grade_result(
    renderer: GradeResultRenderer,
    correct_test_case: IndividualTestCaseResult,
    incorrect_test_case: IndividualTestCaseResult,
) -> None:
    output = renderer.render(
        GradeResult(
            correct=False,
            score=1,
            summary="Summary",
            tests=[correct_test_case, incorrect_test_case],
            errors=["first error", "second errors"],
        ),
    )

    assert "corrected test case" in output
    assert "failed test case" in output
    assert "first error" in output
    assert "second error" in output
