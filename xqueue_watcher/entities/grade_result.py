# pylint: disable=missing-class-docstring
from typing import List, Tuple

from pydantic import BaseModel

# The meaning of each element:
#   short_description: str, long_description:str,
#   correct: bool, expected_output: str, actual_output: str
IndividualTestCaseResult = Tuple[str, str, bool, str, str]


class GradeResult(BaseModel):  # noqa
    correct: bool
    score: float
    summary: str
    tests: List[IndividualTestCaseResult]
    errors: List[str]
