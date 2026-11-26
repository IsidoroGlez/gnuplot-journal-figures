# Customizing

Every setting is a variable (full list with defaults and per-journal values in the
[reference](reference.md), and at the top of [`core/fig_core.gpt`](../core/fig_core.gpt)). Precedence: **your variable**, then the journal
profile, then the core default. Lengths are in cm, font sizes in pt.

## Before or after loading

```gnuplot
# before: overrides the profile's value
MARGIN_L = 2.2
TIC_LEN  = 0.2
load FIG_ROOT."/core/fig_core.gpt"

# after: change it and re-apply the style (the margins, tics, key and linetypes)
MARGIN_L = 1.9
load FIG_ROOT."/core/style.gpt"
```

Variables stay defined after a load. Use one gnuplot run per journal, since a second figure in the
same session inherits the first one's settings.

## Margins and tics

The margins (`MARGIN_L/R/B/T`, from the figure edge to the frame) must hold the tic labels and the
axis labels. If they do not, a label falls outside the page and **disappears from the PDF without
a message**. Check with `pdftotext -bbox fig.pdf -` or just look at the figure.

| Change | What to do |
|--------|-----------|
| Tics pointing out (`TIC_DIR = "out"`) | Add `TIC_LEN` to `MARGIN_L` and `MARGIN_B`. Measured: with `TIC_LEN = 0.25` the generic defaults (1.7 / 1.2 cm) lose the axis labels; with 0.15 they do not. |
| A title (`set title TTL('...')`) | Raise `MARGIN_T` (the default 0.3 cm leaves no room; 1.0 cm worked). |
| Larger text or wider tic labels | Raise `MARGIN_L` / `MARGIN_B`; see the table in `journals/_template.gpt`. |
| Minor tics | `MINOR_TICS = 5` (sub-intervals per major tic); `MTIC_RATIO` sets their length. |
| Which sides of the frame are drawn | `BORDER` is gnuplot's border bit mask (31 = all four sides, the default; see `help border`). Not tried here with other values. |

## Text

Tic labels and key entries use the profile's `\normalsize` (`TEXT_PT` points). For any other text:

```gnuplot
set label PT(6, '(a)') at graph 0.08, 0.92 center    # exactly 6 pt; "center" is needed
LABEL_PT = 7                                          # all axis labels; set before loading
set xlabel LBL('x')                                   # LBL/TTL apply LABEL_PT / TITLE_PT
```

Text set with `PT`, `LBL` or `TTL` is **centred on its anchor** by gnuplot, not left-aligned.

## Width

```gnuplot
WIDTH = 12          # cm, bypasses the journal's column table
```

## Legend

`KEY_POS` (e.g. `"bottom right"`), `KEY_BOX = 1`, `KEY_SPACING`, `KEY_SAMPLEN`, `KEY_WIDTH`.
Horizontal legends come out unevenly spaced when entries contain formulas, because gnuplot
measures the raw LaTeX string; a vertical legend aligns well, and a legend placed in a band of
free space above the curves (see `examples/sine_cosine.gpt`) wastes little room. If you set a
`horizontal` key for one panel of a multiplot, say `vertical` for the next one.

## Colours and line styles

Linetypes 1-8 come from the colour-blind palette in `core/palette.gpt`. Colour alone may not be
enough (APS requires figures to work in grayscale): vary the dash type as well, with
`lt 2 dt 2` or `lt 3 dt 4`, as in the examples. To see how a figure reads for other viewers, set
`PALETTE` before loading:

| `PALETTE` | Variant |
|-----------|---------|
| 0 | normal vision (default) |
| 1 | grayscale |
| 2 / 3 / 4 | protanopia / deuteranopia / tritanopia |

To use your own colours, check them first with `tools/palette_check/palette_check.py` (see the
README) and regenerate `core/palette.gpt` with `make palette`.

## Several panels

`examples/two_panel.gpt` uses `multiplot` and sets each panel's margins from `MARGIN_*`: the gap
between panels is a left margin (the second panel needs room for its tic labels and y label).
