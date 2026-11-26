# Nature Portfolio

`JOURNAL = "nature"` — compile with `xelatex` (or `lualatex`); `pdflatex` does not work with this profile's `fontspec` header.

| `C` | Width            |
| --- | ---------------- |
| 1   | 8.8 cm (88 mm)   |
| 2   | 18.0 cm (180 mm) |

Text is Helvetica 7 pt (`\normalsize` = `TEXT_PT` = 7, 7/8 pt leading). The 11.4 cm intermediate width of older templates is intentionally not offered: the guide does not list it.

## What Nature asks for

From the [Nature Portfolio guide to preparing final artwork](https://www.nature.com/documents/NRJs-guide-to-preparing-final-artwork.pdf)
(also see the [formatting page](https://www.nature.com/nphys/submission-guidelines/aip-and-formatting#figures)):

- widths 88 mm (one column) and 180 mm (two columns);
- all text sans-serif, preferably Helvetica or Arial; **at most 7 pt, at least 5 pt**;
- line art as vector files (AI, EPS, PDF);
- a maximum figure height that depends on the length of the legend (see the table in the guide).

The guide gives no minimum line width; the profile uses a 0.5 frame width (0.125 pt).

## What the profile does

- Sets `\normalsize` to 7 pt, so everything gnuplot does not size itself (tic labels, key, titles, axis labels) is 7 pt. Use `PT(n, ...)` for other sizes; the macros `\NatFive`, `\NatSix`, `\NatSeven` (text) and `\NatMathFive`, `\NatMathSix`, `\NatMathSeven` (math) set 5, 6 and 7 pt and are tested to do so.
- `TERM_FONT` is `default,8`, not 7: gnuplot places axis labels from that size and the LaTeX class has no 7 pt (`File size7.clo not found`). The text is still 7 pt.
- Math uses `mathastext[italic,symbolgreek,defaultmathsizes]`: letters, digits , and operators follow Helvetica, and Greek letters (`$\alpha$`, `$\Delta$`) come from the Adobe Symbol font. Without `symbolgreek` they would fall back to Computer Modern. `\NatSymbol{97}`, `{98}`, `{68}`, `{120}`, `{119}` are direct Symbol-font glyphs (alpha, beta, Delta, xi, omega). From the original notes, **not tested here**: if other math symbols (`\partial`, `\infty`, `\pm`) show up as Computer Modern in `pdffonts`, add the `mathastext` options `symbolmisc` / `symbolre`.
- Requires the Adobe Symbol metrics (`psyr`, rendered as StandardSymL), `mathastext` and a font that `fontspec` calls "Helvetica". If you do not have it, see
  [troubleshooting](../troubleshooting.md#font-helvetica-cannot-be-found) (`SANS_FONT`).

## Checking a figure

```sh
pdffonts fig.pdf        # expect Helvetica, Helvetica-Oblique and StandardSymL; no Computer Modern
```

With a clone via `SANS_FONT`, the names are those of the clone (e.g. `NimbusSans-Regular`).

## Caveat

epslatex's workflow is `fig.tex` + `fig-inc.eps`, and `fig.pdf` is the compiled result. The guide asks for editable vector artwork; check whether production prefers the PDF or another format.
