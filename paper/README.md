# Paper

Preprint source in AAAI-27 two-column format (`main.tex`, `refs.bib`).
`figures.py` builds Figures 1 and 2 from `docs/research/<run>/results.json`.
The tables named `figures/tab_*.tex` are written by `scripts/paper_tables.py`
from the outputs of the three analysis scripts; `make tables` runs all four.
`make` builds everything and needs pdflatex (the AAAI style file refuses
XeTeX and LuaTeX). `aaai2027.sty` and `aaai2027.bst` are from the AAAI-27
author kit (https://aaai.org/authorkit27/).
