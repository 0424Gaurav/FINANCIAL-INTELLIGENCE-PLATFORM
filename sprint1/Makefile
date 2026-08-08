PYTHON ?= python

.PHONY: test load ratios report dashboard api clean

test:
	$(PYTHON) -m pytest -q

load:
	$(PYTHON) -m src.etl.build_db

ratios:
	$(PYTHON) -m src.etl.loader --ratios

report:
	$(PYTHON) -m src.etl.validator

dashboard:
	$(PYTHON) -m src.etl.loader --dashboard

api:
	$(PYTHON) -m src.etl.loader --api

clean:
	rmdir /s /q output 2>nul || true
	rmdir /s /q __pycache__ 2>nul || true
