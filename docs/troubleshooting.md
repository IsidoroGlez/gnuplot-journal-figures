# Troubleshooting

## Font "Helvetica" cannot be found

Nature and PNAS set their text in Helvetica through `fontspec`, so `xelatex` stops with

```
! Package fontspec Error: The font "Helvetica" cannot be found.
```

when no font with that name is installed. Since `core/font.gpt` was added, this rarely happens: unless you set `SANS_FONT` yourself, the profile picks the first installed family of Helvetica, Nimbus Sans, TeX Gyre Heros, Arimo, Arial (exact names from `fc-list : family`; on Windows, which has no `fc-list`, it uses Arial) and prints `fig_core: using SANS_FONT = '...'` when it is not Helvetica. The error appears only when none of them is installed (or `fc-list` is missing, e.g., on macOS or Linux without fontconfig). A fontconfig alias from Helvetica to a clone does **not**
help (tried with Nimbus Sans): `fontspec` needs a font that exists under the name it is given. Name the clone instead, before loading `core/fig_core.gpt`:

```gnuplot
SANS_FONT = "Nimbus Sans"      # or "TeX Gyre Heros"; both tested. Other names fontspec can find should work too
```

To force a font in the test suite and the examples, set `TEST_SANS_FONT='Nimbus Sans'` in the environment (`make test` and `examples/build.sh` pass it on as `SANS_FONT`).

List what is installed with `fc-list : family | sort -u`. The figure then embeds the clone (e.g. `NimbusSans-Regular`, `TeXGyreHeros-Regular`); `make test` checks the Nimbus Sans case when it is present. Margins were measured with Helvetica and Nimbus Sans; with another clone, check that the labels are inside the page. Only `xelatex` was tried. To test a font in isolation:

```latex
\documentclass{article}
\usepackage{fontspec}
\setsansfont{Helvetica}
\renewcommand{\familydefault}{\sfdefault}
\begin{document}
Helvetica regular: 0123456789 \textbf{bold} \textit{italic}
\end{document}
```

## An axis label is missing or cut off

The margins are in centimeters and must hold the tic labels and the axis label. Labels that fall completely outside the figure vanish from the PDF without any message. Raise `MARGIN_L` or `MARGIN_B` (set them before loading `fig_core.gpt`). The defaults hold labels such as `-0.8` at the profile's text size; wider tic labels, a larger text size or a title (`MARGIN_T`) need more room. `make test` fails when a label leaves the page.

## `File size7.clo not found`

gnuplot loads the LaTeX class with the size you give in `TERM_FONT` (`"family,size"`), and the class has only some sizes (8, 10 and 12 are used by the profiles here and work; 7 does not exist). Use an available size in `TERM_FONT` and set the real text size with `\normalsize` in the header and `TEXT_PT` (as the Nature profile does).

## `ERROR: C=... not allowed for this journal`

The column count is not one of the journal's widths; the message lists the valid ones. Use `WIDTH = <cm>` to set a width by hand.

## The picture is missing, or LaTeX cannot find `-inc`

gnuplot writes the name you give to `set output` into `\includegraphics`. Give a plain file name (`OUTNAME = "fig1"`, no directory) and compile from the directory that holds the `.tex`.

## Legend samples are misaligned

gnuplot measures legend entries from the raw LaTeX text (`$x^{0.7}$`), not from what is typeset. 

Use `KEY_WIDTH` (negative to shrink the key) or `KEY_SPACING` / `KEY_SAMPLEN`.

## Text set with `PT()` is not where I put it

Text wrapped in a size is centered on its anchor, not aligned. Use the `center` keyword, or compensate for the position.

## `Pango-WARNING ... couldn't load font "default Not-Rotated ..."` with `cairolatex`

The `cairolatex` terminal passes the `TERM_FONT` family to gnuplot's text measuring (Pango), which does not know a font called `default` (Nature, PNAS) or `cmr` (APS), so it falls back to `Sans` and says so. The warning is harmless: the placement of every label in the `.tex` file is identical with `Sans` (checked on `examples/alpha.gpt`), and the text itself is typeset by LaTeX with the profile's fonts. It cannot be silenced by changing the family, because the same name sets `\rmdefault` in the document (APS needs `cmr`).

## `Cannot load input from 'C:\tmp\mi'` (a path with spaces)

The shell split the path of the script at the space. Quote the script path as well as the one inside `-e`:

```powershell
gnuplot -e "JOURNAL='aps'; FIG_ROOT='C:\tmp\mi carpeta\GNUPLOT'" "C:\tmp\mi carpeta\GNUPLOT\examples\sine_cosine.gpt"
```

`FIG_ROOT` itself may contain spaces and backslashes when it is inside single quotes. A misspelled variable (`JORUNAL`) is silently ignored and gives the generic defaults.

