.PHONY: test dev debug type
test:
	uv run pytest

dev:
	uv run cli.py serve --reload
debug:
	uv run -m pdb cli.py
type:
	uv run ty check --output-format concise
migrate:
	uv run cli.py migrate
setpass:
	uv run cli.py setpass
