#!/bin/sh
# Usage: check_pdf.sh file.pdf width_cm height_cm [word:count ...]
# Checks: one page, page size = nominal (+-0.1 mm; TOL_MM in the environment overrides it), every font embedded, no Type 3 fonts,
# no word outside the page, and each given word present exactly `count` times.
# (pdftotext silently drops words that lie entirely outside the page, so a label pushed out
# completely is only detected through the expected word counts.)
pdf=$1; w=$2; h=$3; shift 3
tol=${TOL_MM:-0.1}
expected="$*"
fail=0
[ -f "$pdf" ] || { echo "FAIL $pdf: not generated"; exit 1; }

pages=$(pdfinfo "$pdf" | awk '/^Pages:/ {print $2}')
[ "$pages" = 1 ] || { echo "FAIL $pdf: $pages pages"; fail=1; }

size=$(pdfinfo "$pdf" | awk '/^Page size:/ {print $3, $5}')
set -- $size "$w" "$h"
# pdfinfo reports pt (1/72 in); 1 cm = 72/2.54 pt
awk -v tol="$tol" -v pw="$1" -v ph="$2" -v w="$3" -v h="$4" -v pdf="$pdf" 'BEGIN {
    dw = pw*2.54/72*10 - w*10; dh = ph*2.54/72*10 - h*10
    if (dw < 0) dw = -dw; if (dh < 0) dh = -dh
    if (dw > tol || dh > tol) { printf "FAIL %s: size %.2f x %.2f mm, expected %.2f x %.2f mm\n", pdf, pw*25.4/72, ph*25.4/72, w*10, h*10; exit 1 }
}' || fail=1

notemb=$(pdffonts "$pdf" | tail -n +3 | awk '$(NF-4) != "yes"' | wc -l)
[ "$notemb" = 0 ] || { echo "FAIL $pdf: $notemb font(s) not embedded"; fail=1; }
type3=$(pdffonts "$pdf" | tail -n +3 | grep -c "Type 3")
[ "$type3" = 0 ] || { echo "FAIL $pdf: Type 3 fonts present"; fail=1; }
# every word must lie inside the page (catches labels pushed out by too small margins)
out=$(pdftotext -bbox "$pdf" - | awk -F'"' '
    /<page / { pw = $2; ph = $4 }
    /<word / { if ($2 < -0.5 || $4 < -0.5 || $6 > pw + 0.5 || $8 > ph + 0.5) { n++; w = $0; sub(/.*">/, "", w); sub(/<.*/, "", w); bad = bad " " w } }
    END { if (n) print n " word(s) outside the page:" bad }')
[ -z "$out" ] || { echo "FAIL $pdf: $out"; fail=1; }
for wc in $expected; do
    word=${wc%:*}; want=${wc#*:}
    got=$(pdftotext -bbox "$pdf" - | grep -c ">$word</word>")
    [ "$got" = "$want" ] || { echo "FAIL $pdf: word \"$word\" found $got times, expected $want (label missing?)"; fail=1; }
done
exit $fail
