install:
	pip install -r requirements.txt

test:
	pytest -v

run:
	python -m src.cli -i examples/server.conf -o output.yaml