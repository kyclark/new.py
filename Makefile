.PHONY: test lint install

test:
	uv run pytest -xv

lint:
	uv run flake8 src tests
	uv run pylint src tests

install:
	uv tool install --force .
