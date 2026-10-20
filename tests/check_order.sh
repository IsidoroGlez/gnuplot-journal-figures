#!/bin/sh
# Usage: check_order.sh file.pdf word1 word2 ...
# Looks up each word in the PDF and checks that the heights of their text boxes are strictly
# increasing in the order given (i.e. that the type sizes really differ and are ordered).
# Prints the heights in pt. With "=" between two words it requires them to be equal (+-4 %).
# With CHECK_LOOSE=1 equal neighbours are accepted (the document class may map two commands
# to the same size, e.g. \tiny and \scriptsize at 8 pt) but the last word must be at least
# twice as tall as the first.
pdf=$1; shift
pdftotext -bbox "$pdf" - | awk -F'"' -v words="$*" -v loose="${CHECK_LOOSE:-0}" '
    />[^<]+<\/word>/ { w=$0; sub(/.*">/, "", w); sub(/<.*/, "", w); h[w] = $8 - $4 }
    END {
        n = split(words, a, " "); ok = 1; line = ""; prev = ""; op = ">"
        for (i = 1; i <= n; i++) {
            if (a[i] == "=") { op = "="; continue }
            if (!(a[i] in h)) { print "FAIL: word \"" a[i] "\" not found in " FILENAME; exit 1 }
            line = line sprintf(" %s=%.2f", a[i], h[a[i]])
            if (prev != "") {
                if (op == ">" && !(h[a[i]] > h[prev] * (loose ? 0.98 : 1.02))) ok = 0
                if (op == "=" && (h[a[i]] > h[prev] * 1.04 || h[a[i]] < h[prev] / 1.04)) ok = 0
            }
            prev = a[i]; op = ">"
        }
        if (loose && !(h[prev] >= 2 * h[a[1]])) ok = 0
        print line
        exit !ok
    }'
