.PHONY: install regress list test lint clean

install:
	python -m pip install -e .

regress:
	rtl-regress run

list:
	rtl-regress list

test:
	PYTHONPATH=src python -m unittest discover -s tests

lint:
	PYTHONPATH=src python -m compileall src tests

clean:
	rtl-regress clean
	rm -rf .pytest_cache .ruff_cache src/*.egg-info
