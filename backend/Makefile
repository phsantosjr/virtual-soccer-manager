.PHONY: help migrate makemigrations runserver shell test clean

help:
	@echo "Available commands:"
	@echo "  make migrate          - Run database migrations"
	@echo "  make makemigrations   - Create new migrations"
	@echo "  make runserver        - Run development server"
	@echo "  make shell            - Open Django shell"
	@echo "  make test             - Run tests"
	@echo "  make clean            - Clean Python cache files"

migrate:
	python manage.py migrate

makemigrations:
	python manage.py makemigrations

runserver:
	python manage.py runserver

shell:
	python manage.py shell

test:
	python manage.py test

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

