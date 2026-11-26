#!/bin/sh
# Builds every example in examples/ as a PDF for one journal.
# Usage: examples/build.sh [journal] [output_dir]
#   journal      aps | nature | pnas | ...   (omitted: the generic core defaults)
#   output_dir   default: build/examples
# Each example is a plain gnuplot script; this just supplies JOURNAL and FIG_ROOT, runs gnuplot
# in the output directory and compiles the .tex with the engine the journal profile asks for.
root=$(cd "$(dirname "$0")/.." && pwd)
journal=$1
out=${2:-$root/build/examples}
mkdir -p "$out" && out=$(cd "$out" && pwd) || exit 1
cd "$out" || exit 1

jopt=""
[ -n "$journal" ] && jopt="JOURNAL='$journal'; "
# optional: force the sans font of Nature/PNAS (otherwise core/font.gpt picks one)
[ -n "$TEST_SANS_FONT" ] && jopt="${jopt}SANS_FONT='$TEST_SANS_FONT'; "

# which TeX engine does this journal need?
engine=$(gnuplot -e "${jopt}C=1; R=1; FIG_ROOT='$root'; load FIG_ROOT.'/core/fig_core.gpt'; print TEX_ENGINE" 2>&1 \
         | grep -E '^(pdflatex|xelatex|lualatex)$')
[ -n "$engine" ] || { echo "cannot determine the TeX engine for journal '$journal'" >&2; exit 1; }

for f in "$root"/examples/*.gpt; do
    name=$(basename "$f" .gpt)
    gnuplot -e "${jopt}FIG_ROOT='$root'" "$f" 2>&1 | grep -v QStandardPaths
    if ! "$engine" -interaction=batchmode "$name.tex" >/dev/null 2>&1; then
        echo "FAIL $name: $engine failed (see $out/$name.log)" >&2
        exit 1
    fi
    echo "$out/$name.pdf"
done
