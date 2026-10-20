Nature / Springer Nature gnuplot epslatex test pack
==================================================

Files
-----
NATURE_term.gpt        Shared terminal + LaTeX font setup
NATURE_test_fonts.gpt  Test of 5/6/7 pt, LaTeX size modifiers, Greek fonts
NATURE_test_sizes.gpt  Test plot for figure dimensions and general labels

Requirements
------------
- gnuplot with epslatex terminal
- xelatex (fontspec is required; pdflatex will NOT work with the current header)
- Helvetica installed as a system font (found by fontspec as "Helvetica")
- TeX distribution with the Adobe Symbol metrics (psyr; rendered as StandardSymL)
- mathastext package

Run from this directory
-----------------------
  gnuplot NATURE_test_fonts.gpt
  xelatex NATURE_test_fonts.tex

  gnuplot NATURE_test_sizes.gpt
  xelatex NATURE_test_sizes.tex

The size test defaults to C=2 (18.0 cm wide). To test single-column width,
change C=2 to C=1 in NATURE_test_sizes.gpt and rerun. Widths follow the
Nature Portfolio artwork guide for original research/review content:
88 mm (one column), 180 mm (two columns). The 11.4 cm intermediate width
from older templates is intentionally not included because it is not listed
as a standard width in that guide.

Typography notes
----------------
The explicit macros \NatFive, \NatSix and \NatSeven set LaTeX text to 5, 6
and 7 pt. In a standard 10 pt article class, \tiny is 5 pt, \scriptsize is
7 pt and \footnotesize is 8 pt. Verify the actual generated PDF after
compilation, especially if your local LaTeX setup or gnuplot version differs.

Default text size: NATURE_term.gpt redefines \normalsize as 7 pt (7/8 pt
leading), so everything that gnuplot does not size explicitly (tick labels,
key, titles, axis labels) is set at 7 pt. Use \NatFive / \NatSix only where a
smaller size is wanted. Do NOT wrap key titles, labels or tick formats in
{\NatSix ...} unless needed: when the text starts with braces gnuplot emits
it centred (\makebox(0,0){...}) instead of right/left aligned, which breaks
the key and axis label alignment. Plain text keeps the proper alignment.
Do not use font ',10' in the plots: epslatex ignores it.

\NatSymbol{97}, {98}, {68}, {120}, {119} are direct Adobe Symbol-font glyphs
(alpha, beta, Delta, xi, omega in the Symbol encoding). The adjacent math-mode
sample is intentionally included as a comparison: ordinary LaTeX math Greek
letters are not automatically set in Adobe Symbol.

Font check
----------
Goal: the PDF embeds only Helvetica (Helvetica, Helvetica-Oblique) and
StandardSymL, with no Computer Modern. Verify with:
  pdffonts NATURE_test_fonts.pdf
  pdffonts NATURE_test_sizes.pdf

Math is set with mathastext[italic,symbolgreek,defaultmathsizes]: Latin
letters, digits, punctuation, parentheses and operators follow Helvetica, and
the math Greek letters ($\alpha$, $\Delta$, ...) come from the Symbol font.
Without symbolgreek the Greek letters fall back to CMMI/CMR (Computer Modern).
If other math symbols (e.g. \partial, \infty, \pm) show up as CM in pdffonts,
add the mathastext options symbolmisc / symbolre.

The output .tex and .eps files are intentionally retained. Do not delete them
until the test is verified. The .tex file is part of epslatex's compilation
workflow; the EPS holds the vector plot layer.

Important
---------
The Nature guide says figures should be supplied as editable vector artwork
(EPS/PDF etc.). This test uses epslatex's split EPS + TeX workflow for
inspection. If the journal's production system expects one self-contained
vector file, check their preferred final format before submission.

Links of interest
-----------------

https://www.nature.com/nphys/submission-guidelines/aip-and-formatting#figures
https://www.nature.com/documents/NRJs-guide-to-preparing-final-artwork.pdf
