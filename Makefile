.PHONY: install dev run test lint typecheck clean help

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install production dependencies
	pip install -e .

dev: ## Install with development dependencies
	pip install -e ".[dev]"

run: ## Start the Streamlit app
	streamlit run src/soundrefine/app.py

test: ## Run the test suite
	pytest tests/ -v --tb=short

lint: ## Run ruff linter
	ruff check src/ tests/

typecheck: ## Run mypy type checker
	mypy src/soundrefine/

clean: ## Remove build artifacts and cached files
	rm -rf build/ dist/ *.egg-info .pytest_cache .mypy_cache htmlcov .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@echo "Cleaned."
