.PHONY: setup lint format test

setup:    
	uv sync --all-groups
	uv run pre-commit install

lint:     
	uv run ruff check .
	uv run ruff format --check .

format:   
	uv run ruff check --fix .
	uv run ruff format .

test:     
	uv run pytest