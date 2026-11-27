#!/bin/sh
# Runs every journal profile (plus the core defaults, "default") for every allowed number of
# columns, compiles the test figures and checks the PDFs.
#   layout  frame, tics, labels, key, palette
#   lines   line widths and point types/sizes
#   panels  core/layout.gpt: two stacked panels (PANEL, PH, XLABEL, YLABEL), labels inside the page
#   fonts   PT(n, text) sizes (checked proportional to n), unwrapped text size = TEXT_PT,
#           math and the Nature macros
# Real sizes are read from the PDF (tests/pdf_limits.py, needs mutool): the font size of every text
# run, the width of every stroke and the size of every data marker, compared with the journal's
# MIN_TEXT_PT / MAX_TEXT_PT / MIN_LW_PT / MIN_POINT_MM, and
# PT(n) / the unwrapped text compared with the nominal n / TEXT_PT (within 2%; 5% for pdflatex,
# because Computer Modern only has fixed design sizes).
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
have_mutool=1; command -v mutool >/dev/null 2>&1 || have_mutool=0
meta() { sed -n "s/^$2=//p" "$1.meta"; }          # meta FILE KEY
ok()  { echo "ok   $1"; pass=$((pass+1)); }
bad() { echo "FAIL $1"; fail=$((fail+1)); }

# Two passes: the epslatex terminal (all column counts), then cairolatex (transparency; one and two
# columns). cairolatex writes a page whose size is a whole number of points, up to 0.35 mm short, so
# its size tolerance is 0.36 mm instead of 0.1 mm.
for tt in epslatex cairolatex; do
  tsuf=""; topt=""; TOL_MM=0.1
  if [ "$tt" = cairolatex ]; then tsuf=_cairo; topt="; TERM_TYPE='cairolatex'"; TOL_MM=0.36; fi
  export TOL_MM
  for j in $journals; do
    for c in 1 1.5 2 3; do
        [ "$tt" = cairolatex ] && case $c in 1|2) ;; *) continue;; esac
        name=${j}_$c
        # the layout test doubles as the "is this C allowed?" probe
        out=$(gnuplot -e "JOURNAL='$j'; C=$c; FIG_ROOT='$root'$sansopt$topt" "$root/tests/test_layout.gpt" 2>&1)
        if echo "$out" | grep -q "^ERROR: C="; then
            if ls "${name}"_* >/dev/null 2>&1; then bad "$name: rejected but left files behind"; else ok "$name rejected (not a column count of $j)"; fi
            continue
        fi
        if [ "$c" = 3 ]; then bad "$name: C=3 should be rejected"; continue; fi
        for t in layout lines fonts panels; do
            tn=${name}_$t$tsuf
            [ "$t" = layout ] || out=$(gnuplot -e "JOURNAL='$j'; C=$c; FIG_ROOT='$root'$sansopt$topt" "$root/tests/test_$t.gpt" 2>&1)
            if [ ! -f "$tn.meta" ]; then bad "$tn: gnuplot failed: $out"; continue; fi
            w=$(sed -n 's/^W=//p' "$tn.meta"); h=$(sed -n 's/^H=//p' "$tn.meta")
            engine=$(sed -n 's/^ENGINE=//p' "$tn.meta")
            case $t in layout) expect="coordinate:2";; panels) expect="Top:1 Bottom’s:1 Time:1";; *) expect="";; esac
            if ! "$engine" -interaction=batchmode "$tn.tex" >/dev/null 2>&1; then bad "$tn: $engine failed (see build/$tn.log)"; continue; fi
            if ! res=$("$root/tests/check_pdf.sh" "$tn.pdf" "$w" "$h" $expect); then bad "${res#FAIL }"; continue; fi
            ok "$tn ($engine, $w x $h cm)"
            if [ "$have_mutool" = 1 ]; then
                mt=$(meta "$tn" MIN_TEXT_PT); ml=$(meta "$tn" MIN_LW_PT); mp=$(meta "$tn" MIN_POINT_MM); xt=$(meta "$tn" MAX_TEXT_PT)
                case $t in
                    layout) lim="${mt:+--min-text $mt} ${xt:+--max-text $xt} ${ml:+--min-lw $ml} ${mp:+--min-point-mm $mp}";;
                    panels) lim="${mt:+--min-text $mt} ${xt:+--max-text $xt} ${ml:+--min-lw $ml}";;    # no data markers in that figure
                    lines)  lim="${ml:+--min-lw $ml}";;      # its labels are \tiny on purpose
                    *)      lim="";;
                esac
                if [ -n "$mt$ml$mp$xt" ] && [ -n "$(echo $lim)" ]; then
                    res=$(python3 -I "$root/tests/pdf_limits.py" "$tn.pdf" $lim) \
                        && ok "$tn real sizes meet the journal minimum (checked:$(echo " $lim")): $res" \
                        || bad "$tn: below the journal minimum: $res"
                fi
                if [ "$t" = layout ]; then
                    for v in TEXT_PT LABEL_PT TITLE_PT; do
                        x=$(meta "$tn" $v)
                        if [ -n "$mt" ] && awk -v x="$x" -v m="$mt" 'BEGIN{exit !(x>0 && x<m)}'; then bad "$tn: $v=$x is below the minimum $mt pt"; fi
                        if [ -n "$xt" ] && awk -v x="$x" -v m="$xt" 'BEGIN{exit !(x>m)}'; then bad "$tn: $v=$x is above the maximum $xt pt"; fi
                    done
                fi
            fi
            if [ "$t" = fonts ]; then
                tp=$(sed -n 's/^TEXT_PT=//p' "$tn.meta")
                if [ "$have_mutool" = 1 ]; then
                    res=$(python3 -I "$root/tests/pdf_limits.py" "$tn.pdf" --word normal --word 5pt --word 6pt --word 7pt --word 8pt --word 9pt --word 10pt --word 12pt --word 14pt --word 18pt --word 24pt)
                    # Computer Modern only exists in fixed design sizes (14.4, 17.28, 24.88 pt ...) and LaTeX
                    # picks the nearest, so with pdflatex the tolerance is 5% instead of 2%
                    tol=0.02; [ "$engine" = pdflatex ] && tol=0.05
                    bads=$(echo "$res" | awk -F= -v tp="$tp" -v tol="$tol" '
                        /^[0-9.]+pt=/ { n = $1 + 0; if ($2 < n * (1-tol) || $2 > n * (1+tol)) printf " %s=%s", $1, $2 }
                        /^normal=/    { if ($2 < tp * (1-tol) || $2 > tp * (1+tol)) printf " normal=%s(want %s)", $2, tp }')
                    [ -z "$bads" ] && ok "$tn real font sizes equal the nominal ones (PT(n) = n pt, normal = $tp pt)" \
                                   || bad "$tn: real size differs from nominal by more than ${tol}:$bads"
                fi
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
done
unset TOL_MM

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
            alpha)       want="Value:1 Probability:1" ;;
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

[ "$have_mutool" = 1 ] || echo "skip real-size checks (mutool not found)"

# The limit checks must be able to fail: impossible limits on PDFs built above have to be reported
if [ "$have_mutool" = 1 ]; then
    for f in nature_1_layout pnas_1_layout aps_1_layout default_1_layout; do [ -f "$f.pdf" ] && break; done
    if [ -f "$f.pdf" ]; then
        python3 -I "$root/tests/pdf_limits.py" "$f.pdf" --min-text 30 >/dev/null && bad "$f: text limit of 30 pt was not reported" || ok "text limit check fails when the text is too small ($f vs 30 pt)"
        python3 -I "$root/tests/pdf_limits.py" "$f.pdf" --max-text 1 >/dev/null && bad "$f: text maximum of 1 pt was not reported" || ok "text maximum check fails when the text is too large ($f vs 1 pt)"
        python3 -I "$root/tests/pdf_limits.py" "$f.pdf" --min-lw 5 >/dev/null && bad "$f: line limit of 5 pt was not reported" || ok "line-width check fails when lines are too thin ($f vs 5 pt)"
        python3 -I "$root/tests/pdf_limits.py" "$f.pdf" --min-point-mm 10 >/dev/null && bad "$f: point limit of 10 mm was not reported" || ok "point-size check fails when the points are too small ($f vs 10 mm)"
    fi
fi

# no absolute or personal paths, home directories, other projects or private e-mail in tracked files
# or in files that are not ignored (this script excluded: it holds the patterns)
if (cd "$root" && git grep -InE --untracked '(/mnt/[a-z]/|/home/[a-z]|[A-Za-z]:\\\\|Dropbox|\$HOME|EALCD|\bPARI\b|\bFIGS\b|isiglezadalid)' -- . ':!tests/run_tests.sh') >/dev/null 2>&1; then
    bad "absolute paths or personal references found in the repository files"
else ok "no absolute paths or personal references in the repository files"; fi

echo "$pass passed, $fail failed"
[ "$fail" = 0 ]
