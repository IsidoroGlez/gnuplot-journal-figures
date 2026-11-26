#!/bin/sh
# Runs every journal profile (plus the core defaults, "default") for every allowed number of
# columns, compiles the test figures and checks the PDFs.
#   layout  frame, tics, labels, key, palette
#   lines   line widths and point types/sizes
#   fonts   PT(n, text) sizes (checked proportional to n), unwrapped text size = TEXT_PT,
#           math and the Nature macros
# It also checks that invalid column counts are rejected and that no absolute paths are tracked.
# Usage: tests/run_tests.sh [journal ...]     (from anywhere; output goes to build/)
# Environment: TEST_SANS_FONT='Nimbus Sans'  forces SANS_FONT for Nature/PNAS in every build
#              (default: core/font.gpt picks the first installed Helvetica clone)
root=$(cd "$(dirname "$0")/.." && pwd)
build=$root/build
mkdir -p "$build"
cd "$build" || exit 1
# empty build/ by deleting files only (directories are reused: some synced folders refuse rmdir)
find . -type f -delete

journals=${*:-$(cd "$root/journals" && ls ./*.gpt | sed 's|^\./||; s|\.gpt$||' | grep -v '^_' | tr '\n' ' ')default}
pass=0; fail=0
sansopt=""; [ -n "$TEST_SANS_FONT" ] && sansopt="; SANS_FONT='$TEST_SANS_FONT'"
export TEST_SANS_FONT
ok()  { echo "ok   $1"; pass=$((pass+1)); }
bad() { echo "FAIL $1"; fail=$((fail+1)); }

for j in $journals; do
    for c in 1 1.5 2 3; do
        name=${j}_$c
        # the layout test doubles as the "is this C allowed?" probe
        out=$(gnuplot -e "JOURNAL='$j'; C=$c; FIG_ROOT='$root'$sansopt" "$root/tests/test_layout.gpt" 2>&1)
        if echo "$out" | grep -q "^ERROR: C="; then
            if ls "${name}"_* >/dev/null 2>&1; then bad "$name: rejected but left files behind"; else ok "$name rejected (not a column count of $j)"; fi
            continue
        fi
        if [ "$c" = 3 ]; then bad "$name: C=3 should be rejected"; continue; fi
        for t in layout lines fonts; do
            tn=${name}_$t
            [ "$t" = layout ] || out=$(gnuplot -e "JOURNAL='$j'; C=$c; FIG_ROOT='$root'$sansopt" "$root/tests/test_$t.gpt" 2>&1)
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

# Examples: each one must build for each journal, fit in its page and carry its axis labels
for j in $journals; do
    jj=$j; [ "$j" = default ] && jj=""
    if ! sh "$root/examples/build.sh" "$jj" "$build/examples/$j" >/dev/null 2>"examples_$j.err"; then
        bad "examples for $j: $(tail -1 "examples_$j.err")"; continue
    fi
    for f in "$root"/examples/*.gpt; do
        n=$(basename "$f" .gpt); pdf=$build/examples/$j/$n.pdf
        case $n in
            sine_cosine) want="Angle:1 Amplitude:1" ;;
            gaussian)    want="Value:1 Probability:1" ;;
            two_panel)   want="Angle:1 Value:1 (a):1 (b):1" ;;
            *)           want="" ;;
        esac
        size=$(pdfinfo "$pdf" | awk '/^Page size:/ {printf "%.4f %.4f", $3*2.54/72, $5*2.54/72}')
        if res=$("$root/tests/check_pdf.sh" "$pdf" $size $want); then ok "example $n for $j"; else bad "example $n for $j: ${res#FAIL }"; fi
    done
done

# Nature and PNAS without Helvetica: with SANS_FONT set to a clone the figure must still build
# (only system fonts visible; skipped when /usr/share/fonts or Nimbus Sans is not there)
if [ -d /usr/share/fonts ] && fc-list 2>/dev/null | grep -qi "nimbus sans"; then
    mkdir -p nimbus
    for j in nature pnas; do
        case " $journals " in *" $j "*) ;; *) continue ;; esac
        tn=${j}_1_layout
        out=$(cd nimbus && FONTCONFIG_FILE="$root/tests/fontconfig-system-fonts-only.conf" \
              gnuplot -e "JOURNAL='$j'; C=1; FIG_ROOT='$root'; SANS_FONT='Nimbus Sans'" "$root/tests/test_layout.gpt" 2>&1)
        w=$(sed -n 's/^W=//p' "nimbus/$tn.meta"); h=$(sed -n 's/^H=//p' "nimbus/$tn.meta")
        if (cd nimbus && FONTCONFIG_FILE="$root/tests/fontconfig-system-fonts-only.conf" xelatex -interaction=batchmode "$tn.tex" >/dev/null 2>&1) \
           && res=$("$root/tests/check_pdf.sh" "nimbus/$tn.pdf" "$w" "$h" coordinate:2) \
           && pdffonts "nimbus/$tn.pdf" | grep -q "NimbusSans" && ! pdffonts "nimbus/$tn.pdf" | grep -qi "Helvetica"; then
            ok "$j with SANS_FONT='Nimbus Sans' and no Helvetica builds and embeds Nimbus Sans"
        else bad "$j with SANS_FONT='Nimbus Sans': ${res:-xelatex failed (see build/nimbus/$tn.log)} $out"; fi
    done
else echo "skip SANS_FONT fallback test (no /usr/share/fonts or Nimbus Sans)"; fi

# no absolute or personal paths in tracked files (this script excluded: it holds the pattern)
if (cd "$root" && git grep -InE '(/mnt/[a-z]/|/home/[a-z]|[A-Za-z]:\\\\)' -- . ':!tests/run_tests.sh') >/dev/null 2>&1; then
    bad "absolute paths found in tracked files"
else ok "no absolute paths in tracked files"; fi

echo "$pass passed, $fail failed"
[ "$fail" = 0 ]
