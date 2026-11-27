# lint
check-format:
    ruff check --fix .

# type check
check-types:
    uv run mypy .

# all
check-all: check-format check-types

