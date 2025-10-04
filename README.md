# XQueue Watcher

A XQueue pull client for Code Grader.

## For Developers

- Run tests, including linting, formatting, dependencies safty and unit tests:

  ```sh
  make test
  ```

- Automatically fix code formatting:

  ```sh
  make test-format
  ```

- Bundle `xqueue_watcher` and `mock_xqueue` executable files:

  ```sh
  make bundle
  ```

- Run `mock_xqueue` and `xqueue_watcher` for testing:

  ```sh
  make bundle
  make build-dev
  make up-dev
  ```

- Releasing a new version:

  ```sh
  make bundle
  make build
  ```

![workflow](workflow.png)
