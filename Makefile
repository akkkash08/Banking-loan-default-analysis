.PHONY: data test

data:
	python src/data_pipeline.py

test:
	pytest -q
