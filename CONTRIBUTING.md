# Contributing

Thanks for helping to make journal figures less painful. The most useful contributions are a new
journal profile, a correction to the numbers of an existing one (with the source), and a fix for a
case where a figure comes out wrong.

You are welcome to use, adapt and share this project (see the licence). Changes proposed here are
reviewed and checked by the maintainer before anything is merged, so a pull request may take time
or come back with questions; a fork is the quickest way to get your own version.

## Before you start

```sh
make test       # builds and checks every journal x column count, the examples and the palette tool
```

It needs gnuplot, pdflatex, xelatex, poppler-utils (`pdfinfo`, `pdftotext`, `pdffonts`) and mupdf-tools
(`mutool`, for the real sizes and line widths) for the figures, and python3 with numpy for the palette
tool. It takes about ten minutes. Without Helvetica set `TEST_SANS_FONT="Nimbus Sans"` (see
[troubleshooting](docs/troubleshooting.md)). Do not send a change
that makes it fail.

## A new journal

Follow [docs/adding-a-journal.md](docs/adding-a-journal.md). In short: copy `journals/_template.gpt`,
fill in the values from the journal's guide, set margins that hold the labels at your text size,
run `sh tests/run_tests.sh <name>`, and write `docs/journals/<name>.md` saying where every number
comes from and what you could not verify.

## Changing values or code

- **Cite the source** (URL and date) in the profile header and in `docs/journals/`. A number from a
  secondary source must say it is one.
- **Keep the precedence**: a variable set by the user beats the profile, which beats the core
  default. That is why every profile line is `if (!exists("X")) X = ...`. The two exceptions,
  `colwidth()` and `COLS_HELP`, are explained in the template.
- **No absolute paths or personal references** in the repository files (the test suite checks): use `FIG_ROOT`.
- **Do not put a size or width check only in a comment.** If you add a rule a journal imposes (a
  minimum line width, a minimum text size), declare it as `MIN_TEXT_PT` / `MIN_LW_PT` in the profile
  (the runner then checks the real sizes in the PDF) or say that it is not checked.
- **Write down what you did not test.** The docs are only useful if "tested" means tested.

## Tests

`tests/run_tests.sh` is the runner; `check_pdf.sh`, `check_order.sh` and `check_scale.sh` are its
checks; `pdf_limits.py` measures real font sizes and line widths; `test_layout.gpt`, `test_lines.gpt`,
`test_fonts.gpt` and `test_panels.gpt` are the figures. If you add a
figure, make sure its check can fail: break the thing it guards and see it fail. Several of this
suite's checks had silently passed on everything (or never run) before that was done.

The palette tool has its own `unittest` tests (`make test-palette`). `core/palette.gpt` is generated
from `tools/palette_check/palette_check.py`: edit the palette there and run `make palette`, never
edit the `.gpt` by hand (a test compares them).

## Use of AI

See [Authorship and use of AI](README.md#authorship-and-use-of-ai) in the README. If you use an AI assistant for a contribution, say so in the pull request; every change is checked by the maintainer in any case.

## Licence

By contributing you agree that your contribution is released under the MIT licence of the
project (see [LICENSE](LICENSE)). Do not add copies of a publisher's artwork guide: link them.
