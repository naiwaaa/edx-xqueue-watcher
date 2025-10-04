from typing import Any

import json

import flask
from flask import request

app = flask.Flask(__name__, static_url_path="", static_folder="public")

AUTH_USERNAME = "lms"
AUTH_PASSWORD = "lms"

submission = None
grade_result = None
counter = {"requests": 0, "results": 0}


def main():
    app.run(debug=False, host="0.0.0.0", port=5000)


@app.route("/")
def index() -> Any:
    return flask.send_from_directory("public/", "index.html")


@app.route("/restart/", methods=["POST"])
def restart() -> Any:
    global submission
    global grade_result
    submission = grade_result = None
    counter["requests"] = counter["results"] = 0
    print("Counter was resetted!")
    return flask.jsonify({"return_code": 0, "content": "Restarted"})


@app.route("/get_counter/", methods=["GET"])
def get_counter() -> Any:
    return flask.jsonify({"return_code": 0, "content": flask.json.dumps(counter)})


@app.route("/get_result/", methods=["GET"])
def get_result() -> Any:
    global grade_result
    response = {
        "return_code": 0 if grade_result else 1,
        "content": flask.json.dumps(grade_result),
    }
    grade_result = None
    return flask.jsonify(response)


@app.route("/submit/", methods=["POST"])
def submit() -> Any:
    global submission
    submission = {
        "student_response": request.form["student_response"],
        "grader_payload": request.form["grader_payload"],
    }
    print("Received a submission: ", submission)
    return flask.jsonify({"return_code": 0, "content": "Received a submission"})


@app.route("/xqueue/login/", methods=["POST"])
def login() -> Any:
    counter["requests"] += 1
    username = request.form["username"]
    password = request.form["password"]

    if username == AUTH_USERNAME and password == AUTH_PASSWORD:
        return flask.jsonify({"return_code": 0, "content": "Logged in"})

    print("An xqueue_watcher logged in!")

    return flask.jsonify({"return_code": 1, "content": "Failed to login"})


@app.route("/xqueue/get_submission/", methods=["GET"])
def get_submission() -> Any:
    global submission

    body = None
    if submission:
        body = {
            "student_info": "info",
            "student_response": submission["student_response"],
            "grader_payload": submission["grader_payload"],
        }

    counter["requests"] += 1
    response = {
        "return_code": 0 if body else 1,
        "content": flask.json.dumps(
            {
                "xqueue_header": "0",
                "xqueue_body": flask.json.dumps(body),
                "xqueue_files": "",
            },
        )
        if body
        else "Queue is empty",
    }
    if body:
        print("Submission was retrieved by an xqueue_watcher.")
    submission = None
    return flask.jsonify(response)


@app.route("/xqueue/put_result/", methods=["POST"])
def put_result() -> Any:
    global grade_result
    counter["requests"] += 1
    counter["results"] += 1
    grade_result = json.loads(request.form["xqueue_body"])
    print("Received a grade result: ", grade_result)
    return flask.jsonify({"return_code": 0, "content": "Received a grade result"})


if __name__ == "__main__":
    main()
