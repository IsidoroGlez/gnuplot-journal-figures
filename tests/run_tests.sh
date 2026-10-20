#!/bin/sh
# Runs every journal profile (plus the core defaults, "default") for every allowed number of
# columns, compiles the test figures and checks the PDFs.
#   layout  frame, tics, labels, key, palette
#   lines   line widths and point types/sizes
#   fonts   PT(n, text) sizes (checked proportional to n), unwrapped text size = TEXT_PT,
#           math and the Nature macros
# It also checks that invalid column counts are rejected and that no absolute paths are tracked.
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
        # the layout test doubles as the "is this C allowed?" probe
        out=$(gnuplot -e "JOURNAL='$j'; C=$c; FIG_ROOT='$root'" "$root/tests/test_layout.gpt" 2>&1)
        if echo "$out" | grep -q "^ERROR: C="; then
            if ls "${name}"_* >/dev/null 2>&1; then bad "$name: rejected but left files behind"; else ok "$name rejected (not a column count of $j)"; fi
            continue
        fi
        if [ "$c" = 3 ]; then bad "$name: C=3 should be rejected"; continue; fi
        for t in layout lines fonts; do
            tn=${name}_$t
            [ "$t" = layout ] || out=$(gnuplot -e "JOURNAL='$j'; C=$c; FIG_ROOT='$root'" "$root/tests/test_$t.gpt" 2>&1)
            if [ ! -f "$tn.meta" ]; then bad "$tn: gnuplot failed: $out"; continue; fi
            w=$(sed -n 's/^W=//p' "$tn.meta"); h=$(sed -n 's/^H=//p' "$tn.meta")
            engine=$(sed -n 's/^ENGINE=//p' "$tn.meta")
            case $t in layout) expect="coordinate:2";; *) expect="";; esac
            if ! "$engine" -interaction=batchmode "$tn.tex" >/dev/null 2>&1; then bad "$tn: $engine failed (see build/$tn.log)"; continue; fi
            if ! res=$("$root/tests/check_pdf.sh" "$tn.pdf" "$w" "$h" $expect); then bad "${res#FAIL }"; continue; fi
            ok "$tn ($engine, $w x $h cm)"
            if [ "$t" = fonts ]; then
                tp=$(sed -n 's/^TEXT_PT=//p' "$tn.meta")
                sizes=$("$root/tests/check_scale.sh" "$tn.pdf" 0.15 5pt 6pt 7pt 8pt 9pt 10pt 12pt 14pt 18pt 24pt) && ok "$tn PT(n) gives n pt:$sizes" || bad "$tn: PT(n) sizes not proportional:$sizes"
                sizes=$("$root/tests/check_order.sh" "$tn.pdf" "${tp}pt" = normal) && ok "$tn unwrapped text = TEXT_PT = $tp pt:$sizes" || bad "$tn: unwrapped text is not $tp pt:$sizes"
                if [ "$j" = nature ]; then
                    sizes=$("$root/tests/check_order.sh" "$tn.pdf" five six seven) && ok "$tn Nature text 5<6<7 pt:$sizes" || bad "$tn: Nature text sizes:$sizes"
                    sizes=$("$root/tests/check_order.sh" "$tn.pdf" mfive msix mseven) && ok "$tn Nature math 5<6<7 pt:$sizes" || bad "$tn: Nature math sizes:$sizes"
                fi
            fi
        done
    done
done

# no absolute or personal paths in tracked files (this script excluded: it holds the pattern)
if (cd "$root" && git grep -InE '(/mnt/[a-z]/|/home/[a-z]|[A-Za-z]:\\\\)' -- . ':!tests/run_tests.sh') >/dev/null 2>&1; then
    bad "absolute paths found in tracked files"
else ok "no absolute paths in tracked files"; fi

echo "$pass passed, $fail failed"
[ "$fail" = 0 ]
