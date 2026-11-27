# PNAS

`JOURNAL = "pnas"` — compile with `xelatex` (or `lualatex`).

| `C` | Width   |
| --- | ------- |
| 1   | 8.7 cm  |
| 1.5 | 11.4 cm |
| 2   | 17.8 cm |

Text is Helvetica 8 pt (`\normalsize` = `TEXT_PT` = 8), set up like the Nature profile
(`fontspec`), `TERM_LW = 1` (so `lw 1` is 0.25 pt), left margin 1.4 cm, bottom margin 1.0 cm.

## What PNAS asks for

Sources: the [PNAS digital art guide (PDF)](https://www.pnas.org/pb-assets/authors/digitalart-1675347574760.pdf) and the
[manuscript formatting guidelines](https://www.pnas.org/author-center/submitting-your-manuscript#manuscript-formatting-guidelines).

> **These guides change.** The links below were last read on 2026-11-27 (see each section for what was
> and was not re-read); a publisher may have updated its rules since, and this repository may lag
> behind. Always check the journal's own website before you submit.

Checked against the PDF on 2026-10-20. In the check of 2026-11-27 the PNAS server refused automatic
access to both pages, so they were **not** re-read: confirm the values below on the website.

From the digital art guide:

- widths **8.7 cm** (1 column, 20.5 picas), **11.4 cm** (1.5 columns, 27 picas) and **17.8 cm**
  (2 columns, 42.125 picas); recommended maximum height **22.5 cm** (so keep `W * R <= 22.5`);
- the same font in all figures, standard fonts (Arial, Helvetica, Times, Symbol, ...), **fonts embedded in vector files**;
- text at least **6-8 pt** (so that the file can be reduced if necessary), checked to be at least 6 pt after reduction (`make test` checks that the default text is between 6 and 8 pt, `MIN_TEXT_PT` and `MAX_TEXT_PT`; text you size with `PT(n, ...)` is not limited);
- graph lines at least **0.25 pt** wide;
- RGB colors show online; they shift when converted to CMYK for print.

## What the profile does

- Helvetica at 8 pt, the upper end of the 6-8 pt range, so the text stays readable if PNAS reduces the figure. `TERM_FONT` is `default,8` (gnuplot places labels from this size).
- `TERM_LW = 1` and `BORDER_LW = 1` give 0.25 pt, exactly the minimum: do not use a `lw` below 1.
- Fonts are embedded (checked for every figure by `make test`).
- A font that `fontspec` calls "Helvetica" is needed; see
  [troubleshooting](../troubleshooting.md#font-helvetica-cannot-be-found) for `SANS_FONT`.
