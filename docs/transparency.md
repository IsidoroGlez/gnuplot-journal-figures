# Transparency

The default terminal, `epslatex`, has **no transparency**. Two ways around it:

## 1. Patterns instead of transparency (works everywhere)

Fill with a pattern, as `examples/gaussian.gpt` does for the area within one standard deviation:

```gnuplot
plot inside(x) with filledcurves y=0 fs pattern 4 lc rgb color_c1 notitle, \
     pdf(x, 1) lt 1 title '$\sigma=1$'
```

Patterns also survive grayscale printing, which APS requires. Avoid dense patterns of small elements: APS asks to avoid shading and cross-hatching that is not coarse enough to withstand reproduction.

## 2. `cairolatex` (real transparency)

Set `TERM_TYPE = "cairolatex"` before loading the core. Everything else (profile, margins, `PT()`, palette, line widths) works as usual, and the fill style takes an opacity:

```gnuplot
FIG_ROOT = "/path/to/this/repo"; JOURNAL = "nature"; C = 1; R = 0.75
TERM_TYPE = "cairolatex"
OUTNAME   = "alpha"
load FIG_ROOT."/core/fig_core.gpt"

set style fill transparent solid 0.4 noborder
plot f(x,0.8) w filledcurves y=0 lc rgb color_c6 title '$\sigma=0.8$', \
     f(x,1.5) w filledcurves y=0 lc rgb color_c7 title '$\sigma=1.5$'
set output
```

[`examples/alpha.gpt`](../examples/alpha.gpt) is a complete figure. Compile `alpha.tex` with the profile's engine (`pdflatex` for APS, `xelatex` for Nature and PNAS), as with `epslatex`. What is the same as in `epslatex` (measured on the PDFs, and covered by `make test`):

- font sizes (`PT(n, ...)`, `\normalsize` = `TEXT_PT`, the Nature macros) and the fonts embedded;
- line widths: `lw 1` is 0.25 pt times `TERM_LW`;
- the length of the tics (`TIC_LEN`; the core corrects for the different tic unit of the terminal).

What differs:

- **The page size is a whole number of points**, rounded down: 8.5 cm comes out as 240 pt (8.47 cm) instead of 240.9 pt, Nature 249 pt instead of 249.4 pt, PNAS 246 pt instead of 246.6 pt (up to 0.35 mm short). `make test` allows 0.36 mm for `cairolatex` and 0.1 mm for `epslatex`.
- The output is `<OUTNAME>.tex` plus `<OUTNAME>-inc.pdf` (the graphics layer); keep both together.
- Only `epslatex` and `cairolatex` are supported by `TERM_TYPE`; any other value stops with an error.
- With `epslatex`, `set style fill transparent solid 0.4` is only a lighter tint of the color (checked on `examples/alpha.gpt`): later areas hide earlier ones instead of blending with them. Use `TERM_TYPE = "cairolatex"` for real transparency, or patterns if a requirement of the journal rules transparency out.

Journals generally accept transparency, but each has its own requirements for figures (file format, flattening, color). Check the journal's author instructions for any requirements that affect a transparent figure before you submit
