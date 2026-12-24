PYTHON := $(if $(wildcard .venv/bin/python3),.venv/bin/python3,python3)
PORT ?= 4678
.PHONY: build setup test verify check dev preview

build:
	$(PYTHON) tools/prepare.py
	hugo --config hugo.yaml,.wiki/config.json --cleanDestinationDir --printPathWarnings

setup:
	python3 -m venv .venv
	.venv/bin/python3 -m pip install -r requirements.txt

test:
	$(PYTHON) -m unittest discover -s tests

verify:
	$(PYTHON) tools/verify.py

check: test build
	$(PYTHON) tools/verify.py

dev:
	$(PYTHON) tools/dev.py

preview:
	$(PYTHON) -m http.server $(PORT) --bind 127.0.0.1 --directory dist
