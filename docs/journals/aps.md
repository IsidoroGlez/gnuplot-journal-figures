# APS (Physical Review journals)

`JOURNAL = "aps"` — compile with `pdflatex`.

| `C` | Width |
|-----|-------|
| 1   | 8.5 cm |
| 2   | 17.15 cm |

Text is Computer Modern 12 pt (`\normalsize` = `TEXT_PT` = 12), `TERM_LW = 2` (so `lw 1` is 0.5 pt),
left margin 2.0 cm, bottom margin 1.4 cm.

## What APS asks for, and where it comes from

Checked 2026-10-20.

- [Style basics](https://journals.aps.org/authors/style-basics)
  - One column: **8.5 cm (3 3/8 in)**.
  - 1.5 or 2 columns are allowed "for more detailed figures", but no width is given there.
    The profile uses **17.15 cm (6.75 in)** for two columns, a value taken from secondary sources
    (17.1-17.2 cm), *not* from an APS page. `C = 1.5` is refused because its width is not published.
  - Smallest capital letters and numerals at least **2 mm** tall; data points at least 1 mm across;
    curves at least **0.18 mm (0.5 pt)**; avoid small open symbols, shading and cross-hatching.
  - Preferred file formats: `.ps`, `.eps`, `.jpg`, `.png`. PDF is not on that list (see below).
  - No font family or point size is specified.
- [Guide to acceptable colour online figures](https://journals.aps.org/authors/guide-acceptable-color-online-figures-h24)
  - Every figure must work both in colour (online) and in grayscale (print). Check it with
    `PALETTE = 1` (grayscale) and with the 2-4 variants for colour-blind readers.
  - Captions start with "(Color online)" and name colours with their gray equivalent,
    e.g. "the red (dark gray) line".
- [Axis labels and scales on graphs](https://journals.aps.org/authors/axis-labels-and-scales-on-graphs-h18)
  - Standard unit abbreviations; "units of" before non-standard units; no multiplication sign with
    units; powers of ten as superscripts on the axis, not `1e5`; decimal points, not commas.
  - The examples on that page are images, so the preferred axis-label formats are not in its text.
  - The page says nothing about tic marks, font sizes or line weights.

## Using it

- **Line widths.** `lw 1` is 0.25 pt in `epslatex`; `LINE_LW * TERM_LW * 0.25 pt` must be at least
  0.5 pt. The profile satisfies this with `TERM_LW = 2` and the default `LINE_LW = 1`; do not set
  `LINE_LW` below 1. `tests` shows each width in the `lines` figure.
- **Text size.** In Computer Modern a capital is about 0.68 em tall, so 2 mm needs roughly
  8.5 pt or more. Anything you set with `PT(n, ...)` below that is under APS's minimum.
- **EPS.** The script produces `fig.tex`, `fig-inc.eps` (graphics only, no text) and `fig.pdf`.
  If APS needs a single EPS, convert the PDF: `pdftops -eps fig.pdf fig.eps` (poppler). That gives a
  complete EPSF-3.0 file with the fonts included. Check the current APS instructions for the format
  they accept before submitting.
