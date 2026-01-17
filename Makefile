SHELL := /bin/bash

APP := src.app:app
HOST ?= 127.0.0.1
PORT ?= 8082

.PHONY: help sync dev run lint fmt clean

help:
	@echo "make sync   - create venv + install deps (uv)"
	@echo "make dev    - run with reload"
	@echo "make run    - run without reload"
	@echo "make lint   - ruff check"
	@echo "make fmt    - ruff fix + format"
	@echo "make clean  - remove caches"

sync:
	uv sync

dev: sync
	uv run uvicorn app.main:app --reload --app-dir src --host $(HOST) --port $(PORT)

run: sync
	uv run uvicorn app.main:app --app-dir src --host $(HOST) --port $(PORT)

lint: sync
	uv run ruff check .

fmt: sync
	uv run ruff check . --fix
	uv run ruff format .

clean:
	rm -rf __pycache__ .pytest_cache .ruff_cache
	find . -name "*.pyc" -delete
