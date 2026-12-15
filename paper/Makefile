# Requires aaai2027.sty/aaai2027.bst from the AAAI-27 author kit in this
# directory (https://aaai.org/authorkit27/) and pdflatex: the style file
# refuses XeTeX and LuaTeX, so tectonic cannot build it.
PYTHON ?= python
all: figures tables main.pdf
figures:
	$(PYTHON) figures.py ../docs/research/pilot-h4-sonnet:"4-hop workload" ../docs/research/pilot-long-sonnet-pooled:"6-hop workload (2 seeds)"
# Tables: every tab_*.tex is computed from docs/research/*/runs.jsonl and calls.jsonl.gz.
tables:
	$(PYTHON) ../scripts/cache_dollars.py
	$(PYTHON) ../scripts/failure_split.py
	$(PYTHON) ../scripts/bootstrap_ci.py
	$(PYTHON) ../scripts/paper_tables.py
main.pdf: main.tex refs.bib figures/tab_summary.tex aaai2027.sty aaai2027.bst
	pdflatex -interaction=nonstopmode main && bibtex main && pdflatex -interaction=nonstopmode main && pdflatex -interaction=nonstopmode main
clean:
	rm -f main.aux main.bbl main.blg main.log main.out main.pdf
.PHONY: all figures tables clean
