FLAKE8 = .venv/bin/flake8
MYPY = .venv/bin/mypy
ARGS ?=

install:
	uv sync

run: install
	uv run python -m main $(ARGS)

debug:
	uv run python -m pdb -m main

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +

lint:
	$(FLAKE8) *.py --docstring-convention=google
	$(MYPY) *.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(FLAKE8) *.py --docstring-convention=google
	$(MYPY) *.py --strict

.PHONY: install run debug clean lint lint-strict