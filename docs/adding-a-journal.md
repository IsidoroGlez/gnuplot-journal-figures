# Adding a journal

1. **Copy the template** and name it after the journal (lowercase, no spaces):
   
   ```sh
   cp journals/_template.gpt journals/mycorp.gpt
   ```

2. **Fill in the values from the journal's artwork guide**: the width for each number of columns (`colwidth(c)`, `NaN` for widths it does not offer, and `COLS_HELP` for the error message), the font and size (`TERM_FONT`, plus `\normalsize` and `TEXT_PT` if your header redefines it), the minimum line width (`lw 1` is 0.25 pt, so the effective width is `lw * TERM_LW * 0.25 pt`) and the TeX engine. If the guide gives minimum or maximum text sizes, a minimum line width or a minimum point size, declare them as `MIN_TEXT_PT`, `MAX_TEXT_PT`, `MIN_LW_PT` and `MIN_POINT_MM` (see the template) and the tests will measure them in the PDF. `colwidth` and `COLS_HELP` are **not** guarded with `exists()` on purpose: `exists()` does not work on functions. Every other line keeps its `if (!exists(...))` guard so users can still override it from their script.

3. **Set the margins for your text size.** The margins must hold the tic and axis labels, or labels fall outside the page. The template has the smallest values measured for 7, 8, 10, and 12 pt text (with 0.1 cm added); uncomment and adjust them.

4. **Run the tests for it** (the runner picks up every file in `journals/` not starting with `_`):
   
   ```sh
   sh tests/run_tests.sh mycorp
   ```
   
   For each column count, it builds the layout, line, font and panel figures (with both terminals) and the examples, and checks size, fonts, text inside the page, and axis labels, plus the publisher's minimum and maximum text size, line width and point size if you declared them. A failure message says what is wrong. Look at the PDFs in `build/` as well: the checks cannot tell whether it *looks* right.

5. **Document it** in `docs/journals/mycorp.md` (copy the structure of `aps.md`): the widths and where each number comes from (the URL and the date you checked), what the profile does, and anything you could **not** verify. Say so plainly; a value taken from a forum is not a value from the journal.

Tried exactly this on a copy of the repository with a 9 / 18 cm, 12 pt profile: with the
template's generic margins, the labels left the page, and the tests said so; with the margins from the table, all its checks passed.
