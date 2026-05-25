.PHONY: install run test lint clean

install:
	pip install -e ".[dev]"

run:
	uvicorn app.main:app --reload

test:
	pytest -v

lint:
	ruff check .

clean:
	rm -rf *.db
	rm -rf app/__pycache__ app/endpoints/__pycache__
	rm -rf tests/__pycache__
	rm -rf .pytest_cache
	rm -rf .ruff_cache
