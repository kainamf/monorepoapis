run:
	PYTHONPATH=$(pwd) .venv/bin/uvicorn app.main:app --reload

test:
	PYTHONPATH=$(pwd) .venv/bin/pytest tests/

migrate:
	PYTHONPATH=$(pwd) .venv/bin/alembic upgrade head

makemigrations:
	PYTHONPATH=$(pwd) .venv/bin/alembic revision --autogenerate -m "auto migration"

build:
	docker-compose build

docker-up:
	docker-compose up

docker-down:
	docker-compose down
