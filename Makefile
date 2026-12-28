# Blog agent Makefile — run `make help` for the target list.

PYTHON ?= python3
VENV ?= .venv

.PHONY: help setup digest check build cv-pdf clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

setup: $(VENV)/bin/activate ## Create the Python virtualenv and install dependencies
	@echo "Virtualenv ready in $(VENV). Activate with: source $(VENV)/bin/activate"

$(VENV)/bin/activate: requirements.txt
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt
	touch $@

digest: $(VENV)/bin/activate ## Run the RSS digest locally (requires env vars, see .envrc.example)
	$(VENV)/bin/python scripts/rss_digest.py

check: ## Syntax-check the digest script
	$(PYTHON) -m compileall scripts
	@if command -v ruff >/dev/null 2>&1; then \
		ruff check scripts; \
	else \
		echo "ruff not installed; skipped (optional: pip install ruff)"; \
	fi

build: ## Build the Jekyll site locally (sanity check before publishing)
	bundle exec jekyll build

cv-pdf: ## Render the CV to PDF locally (requires Typst)
	typst compile --font-path fonts cv/jose-carvajal-cv.typ cv/Jose-Carvajal-CV.pdf

clean: ## Remove the virtualenv, scratch files and Jekyll output
	rm -rf $(VENV) .scratch _site
