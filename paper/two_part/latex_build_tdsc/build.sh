#!/bin/bash
# Review-PDF build of the TDSC 12-page version in the IEEE Computer Society (IEEEtran, compsoc) class.
# usage: build.sh <dir with IEEEtran.cls and IEEEtran.bst> <empty work dir outside the repo> [10pt|9pt]
# Needs: pandoc, pdflatex, bibtex, python3, LaTeX packages fvextra and longtable.
# Run first:  python3 -I paper/two_part/build_two_part_manuscript.py --compact --trim   (with PYTHONPATH=paper/two_part)
#             python3 paper/two_part/tdsc_restructure.py
# The IEEE class files are not stored in the repository. prep.py and tabs.py are shared with ../latex_build.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); TWO=$(dirname "$HERE"); T=$(cd "$1" && pwd); W=$2; PT=${3:-10pt}
mkdir -p "$W/figs"; cd "$W"
cp "$T/IEEEtran.cls" "$T/IEEEtran.bst" .
cp "$TWO/out/manuscript_two_part_tdsc.md" src.md
cp "$TWO/out/bibliography_two_part.bib" bibliography.bib
cp "$TWO"/figures_ieee/fig1.pdf "$TWO"/figures_ieee/fig2.pdf "$TWO"/figures_ieee/fig3.pdf figs/
python3 "$TWO/latex_build/prep.py"
python3 "$TWO/latex_build/tabs.py" body.md body2.md
pandoc body2.md -f markdown+pipe_tables+tex_math_dollars+raw_tex -t latex --natbib --no-highlight --top-level-division=section --shift-heading-level-by=-1 -o body.tex
python3 "$HERE/assemble.py"
python3 "$HERE/post.py"
sed -i 's/\\section\*{Acknowledgment}/\\section*{ACKNOWLEDGMENT}/' main.tex
sed -i "s/\[10pt,journal,compsoc\]/[$PT,journal,compsoc]/" main.tex
pdflatex -interaction=nonstopmode main.tex >p1.log 2>&1 || true
bibtex main >bib.log 2>&1 || true
pdflatex -interaction=nonstopmode main.tex >p2.log 2>&1 || true
pdflatex -interaction=nonstopmode main.tex >p3.log 2>&1 || true
pdfinfo main.pdf | grep Pages
echo "latex errors: $(grep -c '^! ' p3.log)  overfull: $(grep -c 'Overfull .hbox' p3.log)"
