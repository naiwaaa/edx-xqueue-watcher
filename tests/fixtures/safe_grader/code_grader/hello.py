import json


def run() -> str:
    return json.dumps(
        {
            "correct": False,
            "score": 0.0,
            "summary": "Incorrect!",
            "tests": [
                (
                    "short description",
                    "long description",
                    False,
                    "expected output",
                    "actual output",
                ),
            ],
            "errors": [NotImplementedError.__name__],
        },
    )
