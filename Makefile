CONFIG ?= config.json

.PHONY: install run debug clean lint package

install:
	uv sync

run:
	@uv run python pac-man.py $(CONFIG)

debug:
	uv run python -m pdb pac-man.py $(CONFIG)

clean:
	find . -type d \( -name __pycache__ -o -name .mypy_cache \
		-o -name build -o -name dist \) \
		-not -path "./.venv/*" -prune -exec rm -rf {} +

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

package:
	uv run pyinstaller pac-man.spec --noconfirm
	uv run python -m zipfile -c dist/pac-man-linux.zip dist/pac-man