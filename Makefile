.PHONY: run sast bandit semgrep audit up down zap test

run:
	python src/db.py && waitress-serve --listen=127.0.0.1:5000 --app-dir=src app:app

test:
	python -m pytest -q tests

bandit:
	bandit -r src

semgrep:
	semgrep scan --config p/python --config p/flask

audit:
	pip-audit -r requirements.txt

sast: bandit semgrep audit

up:
	docker compose up -d --build

down:
	docker compose down

zap:
	mkdir -p reports/zap && docker run --rm --add-host=host.docker.internal:host-gateway -v "$$PWD/reports/zap:/zap/wrk" ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://host.docker.internal:5000 -a -r zap.html -J zap.json -I
