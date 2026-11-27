# Nature Portfolio

`JOURNAL = "nature"` — compile with `xelatex` (or `lualatex`); `pdflatex` does not work with this profile's `fontspec` header.

| `C` | Width            |
| --- | ---------------- |
| 1   | 8.8 cm (88 mm)   |
| 2   | 18.0 cm (180 mm) |

Text is Helvetica 7 pt (`\normalsize` = `TEXT_PT` = 7, 7/8 pt leading). The 11.4 cm intermediate width of older templates is intentionally not offered: the guide does not list it.

## What Nature asks for

Sources:
[Nature Portfolio guide to preparing final artwork (PDF)](https://www.nature.com/documents/NRJs-guide-to-preparing-final-artwork.pdf)
and the [formatting page](https://www.nature.com/nphys/submission-guidelines/aip-and-formatting).

> **These guides change.** The links below were last read on 2026-11-27 (see each section for what was
> and was not re-read); a publisher may have updated its rules since, and this repository may lag
> behind. Always check the journal's own website before you submit.

Read on 2026-11-27: the artwork guide PDF (two pages). The formatting page could not be read in that
check (it redirected to a login), so what is said about it comes from the earlier reading of
2026-10-20.

From the artwork guide:

- widths for original research and review content: **88 mm** (one column) and **180 mm** (two columns). The other content types (Perspectives, News & Views, ...) have 58, 121 and 185 mm widths, which this profile does not offer; use `WIDTH = <cm>`;
- maximum height depends on the length of the caption: for 88 mm wide figures about 130 mm (caption < 300 words), 180 mm (< 150 words) or 220 mm (< 50 words); for 180 mm wide figures about 185, 210 or 225 mm;
- all text sans-serif, preferably Helvetica or Arial; **at most 7 pt, at least 5 pt**;
- line art as vector files (AI, EPS, PDF), saved or exported directly from the application that made it, with text, data and lines editable; original research in RGB;
- for the compiled final figure: recommended AI, EPS, PDF, PPT; **not accepted: BMP, GIF, GIMP, JPG, PNG, Tex, TIFF**; at most 50 MB per figure.

`make test` checks that the default text is between 5 and 7 pt (`MIN_TEXT_PT`, `MAX_TEXT_PT`); text you size yourself with `PT(n, ...)` is not limited, so keep it within 5-7 pt.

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

epslatex's workflow is `fig.tex` + `fig-inc.eps`, and `fig.pdf` is the compiled result. The guide lists `Tex` among the formats it does not accept, so submit the compiled **`fig.pdf`** (vector, with the fonts embedded and the text still text), not the `.tex`. If production prefers another vector format, convert the PDF; check the current instructions before submitting.
