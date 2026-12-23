.PHONY: run stop test

run:
	docker compose up --build

stop:
	docker compose down

test:
	docker compose run --rm app pytest

