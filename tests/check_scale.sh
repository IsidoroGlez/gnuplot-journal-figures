#!/bin/sh
# Usage: check_scale.sh file.pdf tolerance word...
# Each word must start with its nominal size in points ("7pt", "12pt"). Checks that the height of
# the text box divided by that size is the same for all words (max/min <= 1 + tolerance), which
# holds only if each text really has its nominal size. Prints height/size for each word.
pdf=$1; tol=$2; shift 2
pdftotext -bbox "$pdf" - | awk -F'"' -v words="$*" -v tol="$tol" '
    />[^<]+<\/word>/ { w=$0; sub(/.*">/, "", w); sub(/<.*/, "", w); h[w] = $8 - $4 }
    END {
        n = split(words, a, " "); min = 1e9; max = 0; line = ""
        for (i = 1; i <= n; i++) {
            if (!(a[i] in h)) { print "FAIL: word \"" a[i] "\" not found"; exit 1 }
            r = h[a[i]] / (a[i] + 0)
            line = line sprintf(" %s=%.3f", a[i], r)
            if (r < min) min = r; if (r > max) max = r
        }
        print line
        exit !(max / min <= 1 + tol)
    }'
