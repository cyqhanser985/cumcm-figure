---
name: cumcm-figure
description: Create, revise and audit figures for Song-font Chinese CUMCM papers — model comparison, sensitivity, validation diagnostics, heatmaps, spatial maps, time series, flowcharts, multi-panel summaries, claim-driven captions and source-data linkage. Use when the user asks for 科研绘图, 论文图表, 可视化, beautiful/polished plots, figure export, or a figure review for a modeling paper.
---

# CUMCM Figure

Figures exist to carry a claim. Every figure this skill produces has a claim, a
data source, a generating script, a body anchor and a caption, and is exported by
one shared style kit so the whole figure set looks like one paper.

**There is exactly one way to do each thing.** Do not improvise a second one.

| Need | Use |
|---|---|
| styling, export, INDEX ledger, font check | `scripts/fig_kit.py` |
| a standard figure family (bars, sensitivity, diagnostics, heatmap, map, flowchart) | `scripts/fig_recipes.py` |
| a quick chart straight from a CSV | `python fig_kit.py plot --csv ... ` |
| upstream style reference (optional) | `scripts/figures4papers_adapter.py index --repo <clone>` |

## Environment first (30 seconds, do it once per project)

`python` may be a Microsoft Store stub that exits 9009 with **no output**. Find a
real interpreter first and use that same path everywhere:

- preferred: `py -3`, `python3`, or an absolute path such as `E:\anaconda\python.exe`;
- avoid `conda run -n base python` for scripts that print Chinese — conda re-echoes
the child's output through the console code page and can die with
`UnicodeEncodeError: 'gbk' codec can't encode character '\ufffd'` even though the
script itself succeeded. If you must use it, redirect to a file and read that file.

```
<interpreter> <skill dir>/scripts/fig_kit.py --selftest
```

It must print `SELFTEST PASSED` and exit 0. It verifies both the CJK font stack
and the tofu detector. If it fails, fix the environment before drawing anything.

## The five hard rules

1. **Style only through `fig_kit`.** Call `setup()` once, then build the figure.
   Never hand-roll `rcParams` in a task script, and never set
   `font.family = "serif"` / `"sans-serif"`: an alias resolves to a single font,
   matplotlib then stops per-glyph fallback, and every Chinese character becomes
   a tofu box (□). `font.family` must be a concrete list — `setup()` builds it.
2. **Export only through `save()`.** It font-checks every text artist, writes
   PNG + vector, and appends one row to `figures/INDEX.md`. It **raises** on tofu
   and warns when content is clipped. Never `plt.show()` as the only output and
   never hand-edit a rendered file.
3. **Never put Chinese and `$...$` in one string.** Mathtext has no CJK glyphs
   and matplotlib does **not** warn about it — the Chinese silently becomes tofu.
   Draw the Chinese and the formula as two separate `text()` calls.
4. **Every number comes from printed script output.** Print it, then copy it into
   the figure, the caption and the paper. Never retype a number by hand.
5. **A figure without a claim and a data source is decoration.** `save()` requires
   both. If you cannot state the claim and the source file, do not draw yet.

## Workflow

1. Write the claim ("this figure shows X under Y") and the source file. If either
   is missing, stop and ask or go find the data.
2. Run the self-test above.
3. Pick the recipe: read `references/figure-recipes.md` and use the closest
   `fig_recipes` function; write a task script only when no recipe fits.
4. Feed it real data, print the numbers it draws, and run it with the verified
   interpreter above.
5. Check the output against the QA gate in `references/figure-standards.md`.
6. Record the body anchor (the sentence that introduces the figure) and the
   caption in the same `save()` call so the INDEX row is complete.
7. A complete figure set normally also needs a **sensitivity** figure and a
   **model/framework** diagram (`fig_recipes.sensitivity`, `fig_recipes.flowchart`).
   Skip this only when the request is a single-figure edit or audit.
8. Report the figure plan, the generated files and the QA result in the output
   contract below, and hand the caption/anchor text to whoever writes the paper.

## Output contract

```text
Figure plan
| Figure | Claim | Data source | Recipe/script | Key numbers |

Generated files
- figures/<name>.png + .pdf (and its INDEX.md row)

QA
- Font/tofu: <selftest result + save() font check>
- Units on every axis:
- Uncertainty shown (error bars / interval / residual spread):
- Numbers traceable to printed output:
- Body anchor / caption:
- Clipping warning: none
```

## Red lines

- No figure without a claim and a data source.
- No hand-typed number anywhere (figure, caption or paper).
- No alias font stack, no Chinese mixed with `$...$` in one string.
- No hiding uncertainty, missing data or poor model fit — add error bars.
- No unexplained acronyms, no unlabeled axes, no missing units.
- No mixing Song/Hei/Kai/YaHei fonts across the figure set.
- No `plt.show()`-only output, no hand-edited PNG/PDF.
- No copying figures4papers sources, images or paper artwork into a contest
  project; use them as style reference only.

## References

| Load when | File |
|---|---|
| choosing a figure family, writing captions, running the QA gate | `references/figure-standards.md` |
| you need the exact signature of a recipe | `references/figure-recipes.md` |
| the user asks for figures4papers / Nature-style visuals | `references/figures4papers-adapter.md` |
| the user asks about paper structure or page budget (not figures) | `references/paper-writing-profile.md` |
