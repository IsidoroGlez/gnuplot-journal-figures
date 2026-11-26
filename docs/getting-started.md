# Getting started

## 1. Check your tools

```sh
gnuplot --version          # developed and tested with 6.0
pdflatex --version         # APS and the generic defaults
xelatex --version          # Nature and PNAS
fc-list : family | grep -iE "helvetica|nimbus sans|heros|arimo|arial"   # Nature and PNAS: at least one (auto-detected)
pdfinfo -v; pdftotext -v   # poppler-utils, used by make test
mutool -v                  # mupdf-tools: real text sizes and line widths in make test
```

`make test` runs the whole test suite; it is the quickest way to know the installation works.

## 2. Your first figure

Make a directory for your figure and write `fig1.gp` there (the output files are written in the
directory you run gnuplot from):

```gnuplot
FIG_ROOT = "/path/to/this/repo"      # absolute, or relative to where you run gnuplot
JOURNAL  = "nature"                  # aps | nature | pnas
C        = 1                         # columns; the journal's profile lists the allowed values
R        = 0.75                      # height / width
OUTNAME  = "fig1"
load FIG_ROOT."/core/fig_core.gpt"

set xlabel 'Time (s)'
set ylabel 'Amplitude (a.u.)'
set xrange [0:2*pi]; set samples 400
plot sin(x) title '$\sin x$', sin(2*x) title '$\sin 2x$'
set output
```

```sh
gnuplot fig1.gp
xelatex fig1.tex        # the engine is TEX_ENGINE in the profile: pdflatex for APS
```

`fig1.pdf` has the **final size of the figure** as its page size, so include it without scaling:

```latex
\includegraphics{fig1.pdf}            % not width=\columnwidth: it is already the column width
```

## 3. Look at what you got

```sh
pdfinfo fig1.pdf | grep "Page size"   # in pt; 1 cm = 28.35 pt
pdffonts fig1.pdf                      # every font must say "yes" under "emb"
```

Nature and PNAS ask for Helvetica or Arial; `pdffonts` should list Helvetica (or the clone you
were detected or chose with `SANS_FONT`) and, for Greek letters in Nature, StandardSymL.

## 4. Next

- Copy an example from [`examples/`](../examples) and change the data: `make examples JOURNAL=aps`
  builds all of them for one journal.
- [Reference](reference.md): every variable, function, macro and command, with defaults.
- [Customizing](customizing.md): margins, tics, text sizes, colours, legend.
- [Journals](journals/aps.md): what each profile does and what its guide says.
- [Troubleshooting](troubleshooting.md): missing fonts, labels that fall off the page.
