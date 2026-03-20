.DEFAULT_GOAL := help
SHELL := /bin/bash
PY := python

.PHONY: help install dev lint fmt type test cov validate score \
        contracts policy infra-up infra-down catalog-ingest clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-18s\033[0m %s\n", $$1, $$2}'

install: ## Install runtime deps + package (editable)
	$(PY) -m pip install -e .

dev: ## Install dev deps + pre-commit hooks
	$(PY) -m pip install -e ".[dev]"
	pre-commit install

lint: ## Ruff lint
	ruff check src tests

fmt: ## Ruff format
	ruff format src tests

type: ## mypy static type check
	mypy

test: ## Run unit tests
	pytest

cov: ## Run tests with coverage report
	pytest --cov --cov-report=term-missing --cov-report=xml

validate: ## Validate ALL data product manifests against the spec + governance
	$(PY) -m datamesh.cli.dpctl validate --all

score: ## Print marketplace health scores for all products
	$(PY) -m datamesh.cli.dpctl score --all

contracts: ## Run buf lint + breaking-change detection
	cd contracts && buf lint && buf breaking --against '.git#branch=main'

policy: ## Run OPA policy unit tests
	opa test governance/policies -v

infra-up: ## Start local mesh substrate (Iceberg/Kafka/Trino/DataHub/OPA)
	docker compose up -d

infra-down: ## Tear down local mesh substrate
	docker compose down -v

catalog-ingest: ## Push all manifests into the catalog/marketplace
	$(PY) -m datamesh.cli.dpctl catalog ingest --all

clean: ## Remove caches and build artifacts
	rm -rf build dist *.egg-info .pytest_cache .ruff_cache .mypy_cache htmlcov
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
