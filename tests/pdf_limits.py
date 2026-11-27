#!/usr/bin/env python3
"""Measure the real font sizes and stroke widths in a PDF (needs mutool) and compare them
with a publisher's minimum.

Usage: python3 -I tests/pdf_limits.py FILE.pdf [--min-text PT] [--max-text PT] [--min-lw PT] [--min-point-mm MM] [--word W ...]

  --min-text PT   every piece of text must have a font size >= PT points (sub/superscripts,
                  recognised as short runs well below the main size, are reported but not checked)
  --max-text PT   no text may have a font size above PT points (+1%); scripts are not checked
  --min-lw PT     every stroked line must be >= PT points wide
  --min-point-mm MM  every data marker must be >= MM millimetres across (markers are the small closed
                  paths, between 0.5 and 8 pt wide and high; the larger side of the box is used)
  --word W        print the font size of the text run that is exactly W (e.g. 5pt); repeatable

Prints one summary line "text min=<pt> lw min=<pt>" (and "W=<pt>" for each --word) and exits 1
when a limit is violated. Sizes come from the PDF itself: the font size of every text run
(`mutool draw -F stext`) and linewidth * scale of every stroke (`mutool trace`), so they include
everything the TeX engine and the terminal did to the nominal values.
"""
import math
import re
import subprocess
import sys


def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def text_runs(pdf):
    """[(text, size_pt)] for every <font> element of the structured text dump."""
    xml = run("mutool", "draw", "-F", "stext", "-o", "-", pdf)
    runs = []
    for m in re.finditer(r'<font name="[^"]*" size="([0-9.]+)">(.*?)</font>', xml, re.S):
        chars = re.findall(r'<char [^>]*c="([^"]*)"', m.group(2))
        runs.append(("".join(chars).replace("&amp;", "&"), float(m.group(1))))
    return runs


def stroke_widths(pdf):
    """Real width in pt of every stroked path: linewidth times the scale of its transform."""
    out = []
    for m in re.finditer(r'<stroke_path linewidth="([0-9.eE+-]+)"[^>]*? transform="([^"]+)"',
                         run("mutool", "trace", pdf)):
        a, b, c, d = (float(v) for v in m.group(2).split()[:4])
        out.append(float(m.group(1)) * math.sqrt(abs(a * d - b * c)))
    return out


def marker_sizes(pdf):
    """Larger side (pt) of the bounding box of every marker-sized path (data points): the marker's size
    across (for a triangle its base, not its height)."""
    out = []
    for m in re.finditer(r'<(?:fill_path|stroke_path)\b[^>]*transform="([^"]+)">(.*?)</(?:fill_path|stroke_path)>',
                         run("mutool", "trace", pdf), re.S):
        a, b, c, d = (float(v) for v in m.group(1).split()[:4])
        xs = [float(v) for v in re.findall(r'\bx\d?="([-0-9.eE]+)"', m.group(2))]
        ys = [float(v) for v in re.findall(r'\by\d?="([-0-9.eE]+)"', m.group(2))]
        if len(xs) < 3 or len(xs) != len(ys):
            continue
        w = (max(xs) - min(xs)) * math.hypot(a, b)
        h = (max(ys) - min(ys)) * math.hypot(c, d)
        if 0.5 <= w <= 8 and 0.5 <= h <= 8:
            out.append(max(w, h))
    return out


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    pdf, min_text, max_text, min_lw, min_pt, words = argv[0], None, None, None, None, []
    i = 1
    while i < len(argv):
        if argv[i] == "--min-text":
            min_text = float(argv[i + 1]); i += 2
        elif argv[i] == "--max-text":
            max_text = float(argv[i + 1]); i += 2
        elif argv[i] == "--min-lw":
            min_lw = float(argv[i + 1]); i += 2
        elif argv[i] == "--min-point-mm":
            min_pt = float(argv[i + 1]); i += 2
        elif argv[i] == "--word":
            words.append(argv[i + 1]); i += 2
        else:
            print("unknown argument " + argv[i]); return 2

    allruns = [(t, s) for t, s in text_runs(pdf) if t.strip()]
    top = max((s for _, s in allruns), default=0)
    # Sub/superscripts are typeset smaller than the text around them (75% of it). A run of at most
    # two characters that is clearly smaller than the largest text of the page is taken as one:
    # it is reported but does not count against the minimum (publishers' limits are about text).
    scripts = [(t, s) for t, s in allruns if len(t.strip()) <= 2 and s < 0.9 * top]
    runs = [r for r in allruns if r not in scripts]
    widths = stroke_widths(pdf)
    smin = min((s for _, s in runs), default=float("nan"))
    wmin = min(widths, default=float("nan"))
    print("text min=%.2f max=%.2f pt (%d runs; scripts min=%.2f)  lw min=%.3f pt (%d strokes)"
          % (smin, max((s for _, s in runs), default=float("nan")), len(runs),
             min((s for _, s in scripts), default=float("nan")), wmin, len(widths)))
    status = 0
    if min_pt is not None:
        marks = marker_sizes(pdf)
        if not marks:
            print("FAIL: no data markers found to measure"); status = 1
        else:
            dmin = min(marks) * 25.4 / 72
            print("points min=%.2f mm (%d markers)" % (dmin, len(marks)))
            if dmin < min_pt - 0.005:
                print("FAIL: data points %.2f mm across, below %.2f mm" % (dmin, min_pt)); status = 1
    for w in words:
        sizes = [s for t, s in allruns if t == w]
        if not sizes:
            print("FAIL: text run '%s' not found" % w); status = 1
        else:
            print("%s=%.2f" % (w, min(sizes)))
    if min_text is not None and runs and smin < min_text - 0.005:
        small = sorted({(t, s) for t, s in runs if s < min_text - 0.005}, key=lambda x: x[1])[:5]
        print("FAIL: text below %.2f pt: %s" % (min_text, ", ".join("'%s' %.2f" % x for x in small)))
        status = 1
    smax = max((s for _, s in runs), default=float("nan"))
    if max_text is not None and runs and smax > max_text * 1.01:
        big = sorted({(t, s) for t, s in runs if s > max_text * 1.01}, key=lambda x: -x[1])[:5]
        print("FAIL: text above %.2f pt: %s" % (max_text, ", ".join("'%s' %.2f" % x for x in big)))
        status = 1
    if min_lw is not None and widths and wmin < min_lw - 0.0005:
        print("FAIL: line width %.3f pt below %.3f pt" % (wmin, min_lw))
        status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
