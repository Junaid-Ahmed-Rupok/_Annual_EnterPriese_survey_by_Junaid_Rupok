.PHONY: install fetch check report audit test lint
install: ; pip install -e ".[dev]"
fetch: ; aes fetch
check: ; aes check
report: ; aes report --readme README.md
audit: ; aes audit && python scripts/make_banner.py
test: ; pytest --cov=nz_enterprise
lint: ; ruff check . && ruff format --check . && mypy
