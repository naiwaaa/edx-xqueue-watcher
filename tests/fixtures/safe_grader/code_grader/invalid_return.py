import json


def run() -> str:
    return json.dumps(
        {
            "correct": False,
            "score": 0.0,
        },
    )
