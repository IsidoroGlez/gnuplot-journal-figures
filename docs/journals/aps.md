# APS (Physical Review journals)

`JOURNAL = "aps"` — compile with `pdflatex`.

| `C` | Width    |
| --- | -------- |
| 1   | 8.5 cm   |
| 1.5 | 12.75 cm |
| 2   | 17.0 cm  |

Text is Computer Modern 12 pt (`\normalsize` = `TEXT_PT` = 12), `TERM_LW = 2` (so `lw 1` is 0.5 pt), left margin 2.0 cm, bottom margin 1.4 cm.

## What APS asks for, and where it comes from

> **These guides change.** The links below were last read on 2026-11-27 (see each section for what was
> and was not re-read); a publisher may have updated its rules since, and this repository may lag
> behind. Always check the journal's own website before you submit.

Read on 2026-11-27: the [Style basics](https://journals.aps.org/authors/style-basics) page and the
[APS Journals Style Guide for Authors (PDF)](https://res.cloudinary.com/apsphysics/image/upload/APS_Journals_Style_Guide_Authors022326_rwlapn.pdf),
section "U. Figures" (it repeats and extends the web page). The two pages below it were last read on
2026-10-20.

- [Style basics](https://journals.aps.org/authors/style-basics) and the style guide
  - The guide adds, under "Content": "Figures must have a clear background and unbroken lines with as much black-white contrast as possible. When sized for the journal page, the symbol width and lettering height should be at least 2 mm and make the diameter of each data point at least 1 mm. Avoid small open symbols that tend to fill in, small dots and decimal points, and shading or cross-hatching that is not coarse enough to withstand reproduction. [...] curves and lines should have consistent line widths of at least 0.18 mm (0.5 point). Avoid using only color to identify different lines or sections of an image [...]. Instead, use different styles of lines and/or symbols as well."
  - So shading and cross-hatching are to be avoided only when *not coarse enough to withstand reproduction* (the web page says "avoid ... shading, and cross-hatching" without that qualification).
  - The web page says "capital letters and numerals" at least 2 mm; the guide says "lettering height". The profile uses the stricter reading (numerals, see below).
  - For *Physical Review Fluids* the guide gives a different single-column width (5.5 in, 13.9 cm); this profile follows the 8.5 cm of the other journals.
  - Axes: units in parentheses, not square brackets; consistent lettering with the body text; subfigures labelled (a), (b).
  - One column: **8.5 cm (3 3/8 in)**.
  - 1.5 or 2 columns are allowed "for more detailed figures", but no width is given there. The profile uses the one-column width times the number of columns: **12.75 cm** for 1.5 and **17.0 cm** for 2. Those two widths are a convention of this repository, *not* published by APS; use `WIDTH = <cm>` for another value.
  - "Size to the width of a single manuscript column (8.5 cm or 3 3/8 in) or 1.5 or 2 columns for more detailed figures. Ensure that content and details are readable at this size." (Readability is not something the tests can check; they check the minimum sizes below.)
  - "Make the height of the smallest capital letters and numerals at least 2 mm and make the diameter of each data point at least 1 mm. Make a curve's linewidth at least 0.18 mm (0.5 point). Avoid small open symbols, shading, and cross-hatching in figures."
  - Preferred file formats on the web page: `.ps`, `.eps`, `.jpg`, `.png`. PDF is not on that list (see below). For color-online-only figures the page requires a `.ps` or `.eps` file.
  - No font family or point size is specified.
- [Guide to acceptable color online figures](https://journals.aps.org/authors/guide-acceptable-color-online-figures-h24)
  - Every figure must work both in color (online) and in grayscale (print). Check it with `PALETTE = 1` (grayscale) and with the 2-4 variants for color-blind readers.
  - Captions start with "(Color online)" and name colors with their gray equivalent,
    e.g. "the red (dark gray) line".
- [Axis labels and scales on graphs](https://journals.aps.org/authors/axis-labels-and-scales-on-graphs-h18)
  - Standard unit abbreviations; "units of" before non-standard units; no multiplication sign with units; powers of ten as superscripts on the axis, not `1e5`; decimal points, not commas.
  - The examples on that page are images, so the preferred axis-label formats are not in its text.
  - The page says nothing about tic marks, font sizes, or line weights.

## Using it

- **Line widths.** `lw 1` is 0.25 pt in `epslatex`; `LINE_LW * TERM_LW * 0.25 pt` must be at least 0.5 pt. The profile satisfies this with `TERM_LW = 2` and the default `LINE_LW = 1`; do not set `LINE_LW` below 1. `tests` shows each width in the `lines` figure.
- **Text size.** APS asks for capitals **and numerals** at least 2 mm tall. In Computer Modern, the capitals are 0.683 em and the numerals 0.644 em (measured with TeX: at 12 pt a `H` is 8.2 pt and a `0` is 7.73 pt), so the numerals decide: the font size must be at least 2 mm / 0.644 = **8.8 pt** (`MIN_TEXT_PT`). Anything you set with `PT(n, ...)` below that is under APS's minimum. Sub- and superscripts (75 % of the text: 7.97 pt, numerals about 1.8 mm) are reported by the tests but not checked, as for the other journals.
- **Data points.** At least 1 mm across (`MIN_POINT_MM`). gnuplot's `ps 1` is 3.2 pt (1.1 mm) in `epslatex` and `cairolatex`, so the profile sets `POINT_SIZE = 1` (the core default 0.6 gives 0.67 mm). The tests measure the markers of the `layout` figure in the PDF (the larger side of each marker, i.e., the base of a triangle).
- **Open symbols.** APS says to avoid *small* open symbols ("that tend to fill in"). Line types 7 (open square) and 8 (open circle) are drawn `OPEN_POINT_RATIO = 1.5` times larger in this profile (4.7 pt). There are only six distinct filled symbols, so you can't fill all eight line types; vary the dash type as well.
- **Line widths, strictly.** 0.18 mm is 0.51 pt, while 0.5 pt (what the profile gives, and the value APS puts in brackets) is 0.176 mm. Set `LINE_LW = 1.02` if you want 0.18 mm exactly.
- **Shading and cross-hatching.** Avoid them unless they are coarse enough to withstand reproduction (the style guide's wording). `examples/gaussian.gpt` uses one coarse pattern fill to show the feature; keep patterns few and large, or use `TERM_TYPE = "cairolatex"` with transparency (see [transparency](../transparency.md)).
- **Do not rely on color alone** to tell lines apart: also vary the dash type or the symbol (the guide asks for it, and the figure must read in grayscale).
- **EPS.** The script produces `fig.tex`, `fig-inc.eps` (graphics only, no text) and `fig.pdf`. If APS needs a single EPS, convert the PDF: `pdftops -eps fig.pdf fig.eps` (poppler). That gives a complete EPSF-3.0 file with the fonts included. Check the current APS instructions for the format they accept before submitting.
