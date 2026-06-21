.PHONY: install test lint typecheck check demo

install:
	python -m pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check .

typecheck:
	mypy src

demo:
	python examples/run_pipeline.py

check: lint typecheck test

