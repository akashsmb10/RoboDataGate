.PHONY: test demo
test:
	python -m pytest -q
demo:
	PYTHONPATH=src:verify python -m datagate.cli demo --out releases/demo
