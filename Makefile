PYTHON ?= python
PIP ?= pip

.PHONY: setup download splits explore lint test eval-baseline eval-dev eval-experiments eval-test eval-injection plot docker-build docker-eval

setup:
	$(PIP) install -e ".[dev,api]"

download:
	$(PYTHON) scripts/download_data.py

splits:
	$(PYTHON) scripts/make_splits.py

explore:
	$(PYTHON) scripts/explore_data.py

lint:
	ruff check src scripts tests

test:
	pytest -v

eval-baseline:
	$(PYTHON) -m clausex.cli eval --extractor baseline_keywords --split dev
	$(PYTHON) -m clausex.cli eval --extractor baseline_keywords --split test --output-dir results/final

eval-dev:
	$(PYTHON) -m clausex.cli eval --extractor full_context --model haiku --prompt-version v2 --split dev

eval-experiments:
	# Experiment A: Prompt versions (v1 vs v2 vs v3) on dev
	$(PYTHON) -m clausex.cli eval --extractor full_context --model haiku --prompt-version v1 --split dev
	$(PYTHON) -m clausex.cli eval --extractor full_context --model haiku --prompt-version v2 --split dev
	$(PYTHON) -m clausex.cli eval --extractor full_context --model haiku --prompt-version v3 --split dev
	# Experiment B: Model comparison (haiku vs sonnet) on dev
	$(PYTHON) -m clausex.cli eval --extractor full_context --model sonnet --prompt-version v2 --split dev
	# Experiment C: Context strategy (full_context vs chunked_bm25) on dev
	$(PYTHON) -m clausex.cli eval --extractor chunked_bm25 --model haiku --prompt-version v2 --split dev
	# Experiment D: Single call vs per-category on dev (sample 15 contracts to bound cost)
	$(PYTHON) -m clausex.cli eval --extractor per_category --model haiku --prompt-version v2 --use-bm25 --split dev --limit 15

eval-test:
	# Run ONCE per frozen final configuration on the untouched test split
	$(PYTHON) -m clausex.cli eval --extractor baseline_keywords --split test --output-dir results/final
	$(PYTHON) -m clausex.cli eval --extractor full_context --model haiku --prompt-version v2 --post-hoc-verify --split test --output-dir results/final
	$(PYTHON) -m clausex.cli eval --extractor chunked_bm25 --model haiku --prompt-version v2 --post-hoc-verify --split test --output-dir results/final
	$(PYTHON) -m clausex.cli eval --extractor full_context --model sonnet --prompt-version v2 --post-hoc-verify --split test --output-dir results/final

eval-injection:
	$(PYTHON) -m clausex.cli eval-injection --extractor full_context --model haiku --prompt-version v2 --split dev --limit 15
	$(PYTHON) -m clausex.cli eval-robustness --extractor full_context --model haiku --prompt-version v2 --split dev --limit 20

docker-build:
	docker compose build

docker-eval:
	docker compose run --rm eval
