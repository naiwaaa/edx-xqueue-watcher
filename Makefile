.DEFAULT_GOAL := help

IMAGE := xqueue-watcher
GITLAB_REGISTRY := registry.gitlab.com/open_edx_research/xqueue-watcher
VERSION = $(shell make --no-print-directory version)

COLOR=\033[0;32m
NC=\033[0m

OBJECTS := $$(find . -type f \( -name *.py -not -path "./tests/fixtures/*" -not -path "./bin/*" -not -path "./mock_xqueue/*" \))

###### Development

.PHONY: update-requirements
update-requirements: ## Update requirements files
	@poetry export --output requirements.txt

.PHONY: format
format: ## Formatting code
	@printf "\n${COLOR}=== Formatting code...${NC}\n"
	-poetry run pyupgrade --py36-plus $(OBJECTS)
	poetry run isort --settings-path pyproject.toml $(OBJECTS)
	poetry run black --config pyproject.toml ./

.PHONY: test
test: test-lint test-unit test-safety ## Run all tests by decreasing priority

.PHONY: test-lint
test-lint: ## Run code linting tests
	@printf "\n${COLOR}=== Running code linting tests...${NC}\n"
	poetry run isort --settings-path pyproject.toml $(OBJECTS)
	poetry run black --config pyproject.toml --diff --check ./
	poetry run darglint -v 2 $(OBJECTS)
	poetry run flake8 --config setup.cfg $(OBJECTS)
	poetry run pylint --rcfile pyproject.toml $(OBJECTS)
	poetry run mypy --config-file setup.cfg $(OBJECTS)

.PHONY: test-unit
test-unit: ## Run unit tests
	@printf "\n${COLOR}=== Running unit tests...${NC}\n"
	@poetry run pytest


.PHONY: test-safety
test-safety: ## Run dependencies safety tests
	@printf "\n${COLOR}=== Running dependencies safety tests...${NC}\n"
	poetry check
	poetry run pip check
	poetry run safety check --full-report

###### Deployment

.PHONY: bundle
bundle: update-requirements ## Bundle packages in two "xqueue_watcher" and "mock_xqueue" executable files
	@printf "\n${COLOR}=== Building $(IMAGE):bundle image for bundling packages...${NC}\n"
	@docker build \
		--tag $(IMAGE):bundle \
		--file dockerfiles/Dockerfile.bundle .
	@printf "\n${COLOR}=== Bundling xqueue_watcher package in a single executable...${NC}\n"
	@docker run --rm --volume=$$(pwd)/dist/:/app/dist $(IMAGE):bundle pyinstaller xqueue_watcher.spec
	@printf "\n${COLOR}=== Testing xqueue_watcher executable file...${NC}\n"
	./dist/xqueue_watcher --help
	./dist/xqueue_watcher --version
	@printf "\n${COLOR}=== Bundling mock_xqueue package in a single executable...${NC}\n"
	@docker run --rm --volume=$$(pwd)/dist/:/app/dist $(IMAGE):bundle pyinstaller mock_xqueue.spec

.PHONY: build
build: ## Build and save xqueue-watcher image ready to run a grader in production
	@echo $(IMAGE)
	@echo $(VERSION)
	@printf "\n${COLOR}=== Building $(IMAGE):$(VERSION) image...${NC}\n"
	@docker build \
		--compress --squash --no-cache \
		--tag $(IMAGE):$(VERSION) \
		--file dockerfiles/Dockerfile.prod .

.PHONY: release-gitlab
release-gitlab:
	@printf "\n${COLOR}=== Creating a release...${NC}\n"
	@npx release-it "v$(VERSION)" --ci
	@printf "\n${COLOR}=== Pushing $(IMAGE):$(VERSION) image to GitLab Container Registry...${NC}\n"
	@docker image tag $(IMAGE):$(VERSION) $(GITLAB_REGISTRY)/$(IMAGE):latest
	@docker image tag $(IMAGE):$(VERSION) $(GITLAB_REGISTRY)/$(IMAGE):"v$(VERSION)"
	@docker image push $(GITLAB_REGISTRY)/$(IMAGE):latest
	@docker image push $(GITLAB_REGISTRY)/$(IMAGE):"v$(VERSION)"

.PHONY: release
release: clean test bundle build release-gitlab ## Release on GitLab

###### Clean up

.PHONY: clean
clean: clean-tmp clean-images ## Clean temporary files, directories and remove all the built images

.PHONY: clean-tmp
clean-tmp: ## Clean temporary files and directories
	@printf "\n${COLOR}=== Cleaning temporary files and directories...${NC}\n"
	@rm -rf dist
	@-find . -regex "^.*\(__pycache__\|\.pytest_cache\|\.coverage\(\|\..*\)\)" -exec rm -rf {} +

.PHONY: clean-images
clean-images: ## Remove all the built xqueue-watcher images
	@printf "\n${COLOR}=== Removing all the built $(IMAGE):* images...${NC}\n"
	@-docker rmi --force $$(docker images -q $(IMAGE) | uniq)

###### Additional commands

.PHONY: version
version: ## Print the current xqueue_watcher version
	@cat pyproject.toml | grep -o '\([0-9]\+\.\?\)\{3\}' | head -1

ESCAPE = 
.PHONY: help
help: ## Print this help
	@grep -E '^([a-zA-Z_-]+:.*?## .*|######* .+)$$' Makefile \
		| sed 's/######* \(.*\)/\n        $(ESCAPE)[1;31m\1$(ESCAPE)[0m/g' \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "\033[33m%-20s\033[0m %s\n", $$1, $$2}'
