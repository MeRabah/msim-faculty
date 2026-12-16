# make all     -> rebuild every figure/table/number, then the report
# make test    -> unit tests
# make report  -> compile report/main.pdf (needs LaTeX)
PY ?= python

.PHONY: all results test report clean

all: results report

results:
	$(PY) scripts/run_all.py

test:
	$(PY) -m pytest -q

report:
	cd report && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

clean:
	cd report && latexmk -C
