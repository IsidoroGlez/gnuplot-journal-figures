# Transparency

The terminal used by every profile, `epslatex`, has **no transparency**. Two ways around it:

## 1. Patterns instead of transparency (works everywhere)

Fill with a pattern, as `examples/gaussian.gpt` does for the area within one standard deviation:

```gnuplot
plot inside(x) with filledcurves y=0 fs pattern 4 lc rgb color_c1 notitle, \
     pdf(x, 1) lt 1 title '$\sigma=1$'
```

Patterns also survive grayscale printing, which APS requires. Avoid dense patterns of small
elements: APS asks to avoid shading and cross-hatching.

## 2. `cairolatex` (real transparency, not integrated into the core)

gnuplot's `cairolatex pdf` terminal supports transparent fills. After loading the core, replace
the terminal and open the output yourself (do **not** set `OUTNAME` before loading, or the core
opens an `epslatex` file first):

```gnuplot
C = 1; R = 0.75
load FIG_ROOT."/core/fig_core.gpt"

set term cairolatex pdf standalone color size W cm, H cm font TERM_FONT lw TERM_LW header TERM_HEADER
set output "alpha.tex"
set style fill transparent solid 0.4 noborder
plot f(x,0.8) w filledcurves y=0 lc rgb color_c6 title '$\sigma=0.8$', \
     f(x,1.5) w filledcurves y=0 lc rgb color_c7 title '$\sigma=1.5$'
set output
```

Compile with the profile's engine (`pdflatex` for APS, `xelatex` for Nature and PNAS). Tried with
those three profiles: they compile and the fonts are the right ones (Computer Modern for APS;
Helvetica and StandardSymL for Nature and PNAS). Differences to know about:

- The page size is rounded to whole points: 8.5 cm came out 240 pt (8.47 cm) instead of 240.9 pt,
  Nature 249 pt instead of 249.4 pt, PNAS 246 pt instead of 246.6 pt (up to 0.3 mm short).
- It is **not covered by `make test`**, and the size checks of the test suite would flag that
  rounding at their 0.1 mm tolerance.
- The output is `alpha.tex` plus `alpha-inc.pdf` (the graphics layer).
- Whether a journal accepts figures with transparency, or flattens them, is something to check in its
  guide. The Nature and PNAS guides (the PDFs) do not mention transparency at all, and the three
  APS pages read for this repository did not either.
