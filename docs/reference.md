# Reference

Every variable, function, macro, and command this repository defines controls the look of a figure. Lengths are in cm, font sizes in pt, line widths in gnuplot `lw` units unless stated. For a guided tour, see [getting started](getting-started.md) and [customizing](customizing.md).

Contents: 

[1. Loading and precedence](#1-loading-and-precedence)

[2. Inputs](#2-inputs)

[3. Settings](#3-settings)

[4. Text](#4-text-functions-and-macros) ·
[5. Lines and colours](#5-lines-colours-and-palette)

[6. Layout commands](#6-layout-commands-corelayoutgpt)
[7. Journal profiles](#7-journal-profiles)

[8. Output files](#8-output-files)
[9. Variables used by the tests](#9-variables-used-by-the-tests)

## 1. Loading and precedence

```gnuplot
FIG_ROOT = "/path/to/this/repo"
JOURNAL  = "nature"
C = 1; R = 0.75
OUTNAME = "fig1"
MARGIN_L = 2.0                              # optional overrides go before the load
load FIG_ROOT."/core/fig_core.gpt"
```

`core/fig_core.gpt` does `reset`, loads the journal profile, fills in every setting that is still undefined, opens the terminal and then loads `core/palette.gpt` and `core/style.gpt`.

Precedence of every setting, highest first:

1. a variable you set **before** the load;
2. the value in the journal profile (`journals/<JOURNAL>.gpt`);
3. the default in `core/fig_core.gpt`.

Variables stay defined after a load, so a second figure in the same gnuplot session inherits them: **use one gnuplot run per figure** (or per journal at least).

To change a setting after the load, assign the variable and re-run `core/style.gpt`, which turns the variables into `set` commands (margins, border, tics, number format, grid, label offsets, key, line types). It is safe to load it as often as you like:

```gnuplot
MARGIN_L = 1.9
load FIG_ROOT."/core/style.gpt"
```

Variables read only when the terminal is opened (`TERM_TYPE`, `TERM_FONT`, `TERM_LW`,
`TERM_HEADER`, `WIDTH`, `C`, `R`) cannot be changed this way; set them before `fig_core.gpt`.

## 2. Inputs

| Name       | Required   | Meaning                                                                                                                                         |
| ---------- | ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `C`        | yes        | Number of columns. The profile says which values are allowed; any other value stops gnuplot with `ERROR: C=... not allowed` and writes nothing. |
| `R`        | yes        | Height / width of the figure.                                                                                                                   |
| `FIG_ROOT` | no (`"."`) | Directory that holds `core/` and `journals/`.                                                                                                   |
| `JOURNAL`  | no         | Loads `journals/<JOURNAL>.gpt` (`aps`, `nature`, `pnas`, or your own). Without it the generic core defaults are used.                           |
| `OUTNAME`  | no         | Opens `<OUTNAME>.tex` in the current directory. Without it you open the output yourself with `set output`.                                      |
| `WIDTH`    | no         | Figure width in cm; replaces the width given by `colwidth(C)` (and lets you use any `C`).                                                       |

Derived, available after the load: `W` (width, cm) and `H = R*W` (height, cm). 

Defined by a profile: `colwidth(c)`, a function returning the width in cm of `c` columns or `NaN` if the journal does not offer it, and `COLS_HELP`, the text shown in the error message. See [adding a journal](adding-a-journal.md).

## 3. Settings

Default values are those of `core/fig_core.gpt`; the last columns show what a profile changes.

### Terminal

| Variable      | Default      | APS          | Nature                                         | PNAS                            | Meaning                                                                                                                                                                                                 |
| ------------- | ------------ | ------------ | ---------------------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `TERM_TYPE`   | `"epslatex"` |              |                                                |                                 | `"epslatex"` or `"cairolatex"` (real transparency, see [transparency](transparency.md)). Anything else stops with an error.                                                                             |
| `TERM_FONT`   | `"cmr,10"`   | `"cmr,12"`   | `"default,8"`                                  | `"default,8"`                   | `"family,size"` given to the terminal. gnuplot uses the size to place labels, so it must match the final text size (Nature: the LaTeX class has no 7 pt, so 8 is used and `\normalsize` is set to 7).   |
| `TERM_LW`     | `1`          | `2`          | `1`                                            | `1`                             | Global line-width factor. The width of a line is `lw * TERM_LW * 0.25` pt in both terminals.                                                                                                            |
| `TERM_HEADER` | amsmath      | amsmath      | fontspec, Helvetica, mathastext, Nature macros | fontspec, Helvetica, mathastext | LaTeX preamble of the standalone document. A profile that replaces it also defines `\normalsize`.                                                                                                       |
| `TEX_ENGINE`  | `"pdflatex"` | `"pdflatex"` | `"xelatex"`                                    | `"xelatex"`                     | Engine the `.tex` needs. Informative: nothing in the core runs it; `examples/build.sh` and the tests read it.                                                                                           |
| `SANS_FONT`   | auto         |              | yes                                            | yes                             | Sans font name for `fontspec`. Unset: `core/font.gpt` picks the first installed of Helvetica, Nimbus Sans, TeX Gyre Heros, Arimo, Arial, else `"Helvetica"`; on Windows it uses `"Arial"`. See [troubleshooting](troubleshooting.md). |

### Margins (distance from the edge of the figure to the frame)

| Variable   | Default | APS   | Nature | PNAS  |
| ---------- | ------- | ----- | ------ | ----- |
| `MARGIN_L` | `1.7`   | `2.0` | `1.4`  | `1.4` |
| `MARGIN_R` | `0.3`   |       |        |       |
| `MARGIN_B` | `1.2`   | `1.4` | `1.0`  | `1.0` |
| `MARGIN_T` | `0.3`   |       |        |       |

They must leave room for the tic labels and the axis labels, or a label falls outside the page and disappears from the PDF without a message. A title needs a larger `MARGIN_T`; tics pointing out need `TIC_LEN` more on the left and at the bottom. For per-panel margins see [`PANEL`](#6-layout-commands-corelayoutgpt).

### Frame and tics

| Variable                       | Default | Profile changes           | Meaning                                                                     |
| ------------------------------ | ------- | ------------------------- | --------------------------------------------------------------------------- |
| `BORDER`                       | `31`    |                           | gnuplot border bit mask (31 = bottom, left, top, right).                    |
| `BORDER_LW`                    | `1`     | Nature `0.5`              | Frame line width (`lw` units). Also the box of the key if `KEY_BOX = 1`.    |
| `TIC_LEN`                      | `0.15`  | Nature `0.1`, PNAS `0.12` | Length of major tics (cm). Exact in both terminals.                         |
| `MTIC_RATIO`                   | `0.5`   |                           | Minor / major tic length.                                                   |
| `TIC_DIR`                      | `"in"`  |                           | `"in"` or `"out"`.                                                          |
| `TIC_MIRROR`                   | `1`     |                           | `1`: tics also on the top and right axes.                                   |
| `MINOR_TICS`                   | `0`     |                           | `0`: none; `N > 1`: N sub-intervals per major tic.                          |
| `TIC_FORMAT`                   | `"%g"`  |                           | Number format of the tic labels (`set format xy`).                          |
| `TIC_OFFSET_X`, `TIC_OFFSET_Y` | `0`     |                           | Shift of the x tic labels, in gnuplot character units (`set xtics offset`). |
| `GRID`                         | `0`     |                           | `1`: light grey dotted grid (`lw 0.5`, dash type 3) on x and y major tics.  |

### Text

| Variable                         | Default                                | Meaning                                                                                                               |
| -------------------------------- | -------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `TEXT_PT`                        | size in `TERM_FONT` (Nature 7, PNAS 8) | Size of `\normalsize` in pt: what tic labels and key entries use. A profile that redefines `\normalsize` must set it. |
| `LABEL_PT`                       | `0`                                    | Size of text written as `LBL('...')`; `0` leaves it at `TEXT_PT`.                                                     |
| `TITLE_PT`                       | `0`                                    | Same for `TTL('...')`.                                                                                                |
| `XLABEL_OFFSET`, `YLABEL_OFFSET` | `0`                                    | Shift of the axis labels, in gnuplot character units (`set xlabel offset 0, X`; `set ylabel offset Y, 0`).            |

Tic labels and key entries are not wrapped in size commands on purpose: that breaks their alignment.
To change their size change `\normalsize` in `TERM_HEADER` (and `TEXT_PT`).

### Key (legend)

| Variable      | Default       | Meaning                                                                                                                                                      |
| ------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `KEY_POS`     | `"top right"` | Position words for `set key`.                                                                                                                                |
| `KEY_BOX`     | `0`           | `1`: draw a box with width `BORDER_LW`.                                                                                                                      |
| `KEY_SPACING` | `1.0`         | Vertical spacing of the entries.                                                                                                                             |
| `KEY_SAMPLEN` | `2.0`         | Length of the line sample.                                                                                                                                   |
| `KEY_WIDTH`   | `0`           | Width correction. gnuplot measures entries from the raw LaTeX string, so entries with formulas can misalign their samples; a negative value shrinks the key. |

### Data

| Variable           | Default           | Meaning                                                                       |
| ------------------ | ----------------- | ----------------------------------------------------------------------------- |
| `LINE_LW`          | `1`               | Line width of the eight line types (see below).                               |
| `POINT_SIZE`       | `0.6` (APS `1`)   | Point size (`ps`) of the line types; `ps 1` is 3.2 pt across.                 |
| `OPEN_POINT_RATIO` | `1.0` (APS `1.5`) | Point size of the open symbols (line types 7 and 8) relative to `POINT_SIZE`. |
| `PALETTE`          | `0`               | `0` normal, `1` grayscale, `2` protanopia, `3` deuteranopia, `4` tritanopia.  |

## 4. Text functions and macros

In `epslatex` and `cairolatex` a size cannot be passed to gnuplot's text, so it is put in the text.

| Function         | Result                                                                                          |
| ---------------- | ----------------------------------------------------------------------------------------------- |
| `PT(size, text)` | `{\fontsize{size}{1.2*size}\selectfont text}`: the text at exactly `size` pt, in every journal. |
| `LBL(text)`      | `PT(LABEL_PT, text)`, or `text` unchanged if `LABEL_PT` is 0.                                   |
| `TTL(text)`      | `PT(TITLE_PT, text)`, or `text` unchanged if `TITLE_PT` is 0.                                   |

```gnuplot
set label PT(6, '(a)') at graph 0.08, 0.92 center
set xlabel LBL('Time (s)')
set title  TTL('A title')            # and raise MARGIN_T
```

gnuplot centres wrapped text on its anchor instead of left-aligning it: give labels made with these functions the `center` keyword. Real sizes are checked on the PDF by `make test`; with Computer Modern the size snaps to the nearest design size (`PT(14, ...)` comes out at 14.4 pt).

**Nature macros** (defined in the Nature `TERM_HEADER`, used inside label strings):

| Macro                                          | Meaning                                                      |
| ---------------------------------------------- | ------------------------------------------------------------ |
| `\NatFive`, `\NatSix`, `\NatSeven`             | Sans text at 5, 6, 7 pt (`{\NatSix text}`).                  |
| `\NatMathFive`, `\NatMathSix`, `\NatMathSeven` | The same sizes for mathematics (`{\NatMathSix $\Delta E$}`). |
| `\NatSymbol{n}`                                | Glyph number `n` of the Adobe Symbol font.                   |

## 5. Lines, colours and palette

`core/style.gpt` defines line types 1-8 and `set linetype cycle 8`, all with `lw LINE_LW`:

| Line type | Colour         | Variable   | Point type (`pt`) |
| --------- | -------------- | ---------- | ----------------- |
| 1         | black          | `color_c1` | 7                 |
| 2         | blue           | `color_c6` | 9                 |
| 3         | vermilion      | `color_c7` | 5                 |
| 4         | bluish green   | `color_c4` | 11                |
| 5         | reddish purple | `color_c8` | 13                |
| 6         | sky blue       | `color_c3` | 15                |
| 7         | orange         | `color_c2` | 4                 |
| 8         | wine           | `color_c5` | 6                 |

Point types 4 and 6 (line types 7 and 8) are open symbols; their size is `POINT_SIZE * OPEN_POINT_RATIO`; the others use `POINT_SIZE`. To keep a figure readable in grayscale, also vary the dash type (`dt 2`) as `examples/sine_cosine.gpt` does. `core/palette.gpt` (generated, see the README) defines `color_c1` ... `color_c9` as integers usable in `lc rgb color_c3`, for the chosen `PALETTE`. Normal palette: `c1` black `0x000000`, `c2` orange `0xE69F00`, `c3` sky blue `0x56B4E9`, `c4` bluish green `0x009E73`, `c5` wine `0x882255`, `c6` blue `0x0072B2`, `c7` vermilion `0xD55E00`, `c8` reddish purple `0xCC79A7`, `c9` white `0xFFFFFF` (only for drawing over other colours). Two helper functions are in the file:

| Function              | Meaning                                                                                                               |
| --------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `colorSet(name, rgb)` | Returns the command that defines `color_<name>`; use it with `eval`: `eval colorSet("c10", 0x123456)`.                |
| `colorGet(name)`      | Value of `color_<name>`: `colorGet("c3")` is the same as `color_c3`; useful in loops (`colorGet(sprintf("c%d", i))`). |

## 6. Layout commands (`core/layout.gpt`)

An optional second layout system for figures made of several panels, or for projects that want axis labels at the same distance from the figure edge in every figure. Load it after the core:

```gnuplot
load FIG_ROOT."/core/layout.gpt"
```

It unsets the ordinary `xlabel`, `ylabel` and `y2label`, and replaces them with labels placed in figure coordinates, centred on the panel. The commands return a gnuplot command string, so they are used with `eval`:

| Command                  | Effect                                                                                                                                         |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `eval PANEL(l, r, b, t)` | Margins of the next plot: distance (cm) from the left, right, bottom and top edge of the figure to the frame. Also remembers `b` for `XLABEL`. |
| `eval YLABEL('text')`    | Label 901: y label, rotated, centred on the panel, `YL_X` cm from the left edge of the figure.                                                 |
| `eval Y2LABEL('text')`   | Label 903: the same for the right axis, `Y2L_X` cm from the right edge.                                                                        |
| `eval XLABEL('text')`    | Label 902: x label centred on the panel, `XL_D` cm below its bottom axis.                                                                      |
| `eval NOLABELS`          | Removes labels 901-903 (for a panel without labels).                                                                                           |
| `PH(n, gap)`             | Height of one of `n` stacked panels separated by `gap`: `(H - MB - MT - (n-1)*gap) / n`.                                                       |

Text may contain apostrophes. Labels have fixed numbers, so defining them again moves them to the next panel instead of adding labels; give each panel its own `PANEL`, labels and `plot`.

| Variable               | Default (cm)                | Meaning                                                                                                                                                                                              |
| ---------------------- | --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ML`, `MR`, `MB`, `MT` | `1`, `0.15`, `0.68`, `0.18` | Suggested margins to pass to `PANEL`; the layout itself uses only `MB` and `MT` (in `PH`). `ML` depends on the width of the y tic labels (about 0.85 for one digit, 0.95 for `0.5`, 1.1 for `0.05`). |
| `GAP`                  | `0.8`                       | Suggested gap between stacked panels that have their own x label.                                                                                                                                    |
| `YL_X`, `Y2L_X`        | `0.3`                       | Distance of the y / y2 label centres from the figure edge.                                                                                                                                           |
| `XL_D`                 | `0.47`                      | Distance of the x label below the bottom axis of its panel.                                                                                                                                          |
| `PB`                   | `MB`                        | Bottom margin of the current panel, set by `PANEL`.                                                                                                                                                  |

`ML`, `MR`, `MB`, `MT` have nothing to do with `MARGIN_L/R/B/T`: those apply to a plot made without `PANEL`.

```gnuplot
# two stacked panels sharing the left edge
ML = 1.15                                  # room for y tic labels such as -0.8
h = PH(2, GAP)
eval PANEL(ML, MR, MB + h + GAP, MT);  eval YLABEL('Top'); plot ...
eval PANEL(ML, MR, MB, MT + h + GAP);  eval YLABEL('Bottom'); eval XLABEL('x'); plot ...
```

For several panels use `set multiplot` (see `examples/two_panel.gpt`).

## 7. Journal profiles

`journals/<name>.gpt` define only values, always guarded with `if (!exists(...))` so that yours win: `colwidth`, `COLS_HELP`, `TERM_FONT`, `TERM_LW`, `TERM_HEADER`, `TEX_ENGINE`, `TEXT_PT`, some margins, `TIC_LEN`, `BORDER_LW`, `SANS_FONT` and the publisher minima in [section 9](#9-variables-used-by-the-tests). What each journal asks for, and what was verified, is in
`docs/journals/`.

| `JOURNAL` | `C` (width)                             | Text                  | Engine   |
| --------- | --------------------------------------- | --------------------- | -------- |
| `aps`     | 1 (8.5 cm), 1.5 (12.75 cm), 2 (17.0 cm) | Computer Modern 12 pt | pdflatex |
| `nature`  | 1 (8.8 cm), 2 (18.0 cm)                 | Helvetica 7 pt        | xelatex  |
| `pnas`    | 1 (8.7), 1.5 (11.4), 2 (17.8 cm)        | Helvetica 8 pt        | xelatex  |
| none      | 1 (8.5 cm), 2 (17.5 cm)                 | Computer Modern 10 pt | pdflatex |

## 8. Output files

- `epslatex`: `<OUTNAME>.tex` and `<OUTNAME>-inc.eps`; compiling converts the second one.
- `cairolatex`: `<OUTNAME>.tex` and `<OUTNAME>-inc.pdf`; the page size is a whole number of points.
- gnuplot writes the file name into `\includegraphics`, so compile **from the directory that holds the `.tex`**. The result is `<OUTNAME>.pdf` with the page size equal to the figure size.

## 9. Variables used by the tests

| Variable                       | Meaning                                                                                                 |
| ------------------------------ | ------------------------------------------------------------------------------------------------------- |
| `MIN_TEXT_PT`                  | Publisher's minimum font size in pt (APS 8.8, i.e. 2 mm numerals in Computer Modern; Nature 5; PNAS 6). |
| `MAX_TEXT_PT`                  | Publisher's maximum font size in pt (Nature 7, PNAS 8; APS gives none). Checked on the default text of the `layout` and `panels` test figures, not on text you size with `PT(n, ...)`. |
| `MIN_LW_PT`                    | Publisher's minimum line width in pt (APS 0.5, PNAS 0.25; Nature gives none).                           |
| `MIN_POINT_MM`                 | Publisher's minimum data-point size in mm (APS 1; the others give none).                                |
| `TEST_SANS_FONT` (environment) | Forces `SANS_FONT` for Nature and PNAS in `make test` and `examples/build.sh`.                          |

They do not change the figure. `make test` measures the real sizes in each PDF and compares them with these values; see the *Tests* section of the README.
