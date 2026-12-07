FLAKE8 = .venv/bin/flake8
MYPY = .venv/bin/mypy
ARGS ?=

install:
	uv sync

run: install
	uv run python -m src $(ARGS)

debug:
	uv run python -m pdb -m src

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +

lint:
	$(FLAKE8) src --docstring-convention=google
	$(MYPY) src --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(FLAKE8) src --docstring-convention=google
	$(MYPY) src --strict

.PHONY: install run debug clean lint lint-strict