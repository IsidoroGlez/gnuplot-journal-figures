#!/bin/sh
# Runs every journal profile for every allowed number of columns, compiles the figure
# and checks the PDF. Also checks that invalid column counts are rejected.
# Usage: tests/run_tests.sh [journal ...]     (from anywhere; output goes to build/)
root=$(cd "$(dirname "$0")/.." && pwd)
build=$root/build
mkdir -p "$build"
cd "$build" || exit 1
rm -f ./*

journals=${*:-$(cd "$root/journals" && ls ./*.gpt | sed 's|^\./||; s|\.gpt$||' | grep -v '^_' | tr '\n' ' ')default}
pass=0; fail=0
ok()  { echo "ok   $1"; pass=$((pass+1)); }
bad() { echo "FAIL $1"; fail=$((fail+1)); }

for j in $journals; do
    for c in 1 1.5 2 3; do
        name=${j}_$c
        out=$(gnuplot -e "JOURNAL='$j'; C=$c; FIG_ROOT='$root'" "$root/tests/test_layout.gpt" 2>&1)
        if echo "$out" | grep -q "^ERROR: C="; then
            # rejected: it must not leave a figure behind
            if [ -f "$name.tex" ]; then bad "$name: rejected but wrote $name.tex"; else ok "$name rejected (not a column count of $j)"; fi
            continue
        fi
        if [ "$c" = 3 ]; then bad "$name: C=3 should be rejected"; continue; fi
        if [ ! -f "$name.meta" ]; then bad "$name: gnuplot failed: $out"; continue; fi
        w=$(sed -n 's/^W=//p' "$name.meta"); h=$(sed -n 's/^H=//p' "$name.meta")
        engine=$(sed -n 's/^ENGINE=//p' "$name.meta")
        if ! "$engine" -interaction=batchmode "$name.tex" >/dev/null 2>&1; then bad "$name: $engine failed (see build/$name.log)"; continue; fi
        if res=$("$root/tests/check_pdf.sh" "$name.pdf" "$w" "$h"); then ok "$name ($engine, ${w} x ${h} cm)"; else bad "${res#FAIL }"; fi
    done
done

# Nature: \NatMathFive/Six/Seven must be three different sizes (5:6:7 pt)
case " $journals " in *" nature "*)
    gnuplot -e "FIG_ROOT='$root'" "$root/tests/test_nature_math.gpt" >/dev/null 2>&1
    xelatex -interaction=batchmode nature_math.tex >/dev/null 2>&1
    if sizes=$(pdftotext -bbox nature_math.pdf - 2>/dev/null | awk -F'"' '/>(five|six|seven)</ {printf "%.2f ", $8-$4}') && \
       echo "$sizes" | awk '{ r1=$2/$1; r2=$3/$2; exit !(r1>1.1 && r1<1.3 && r2>1.1 && r2<1.25) }'; then
        ok "nature math sizes 5/6/7 pt ($sizes)"
    else bad "nature math sizes not 5/6/7 pt (heights: $sizes)"; fi ;;
esac

# no absolute or personal paths in tracked files (this script and the CI file excluded)
if (cd "$root" && git grep -InE '(/mnt/[a-z]/|/home/[a-z]|[A-Za-z]:\\\\)' -- . ':!tests/run_tests.sh') >/dev/null 2>&1; then
    bad "absolute paths found in tracked files"
else ok "no absolute paths in tracked files"; fi

echo "$pass passed, $fail failed"
[ "$fail" = 0 ]
