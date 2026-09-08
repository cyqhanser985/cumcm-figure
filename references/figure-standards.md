# Figure standards

Details and checklists behind SKILL.md. The five hard rules live in SKILL.md and
are not repeated here.

## 1. Pick the figure family

| What you must show | Figure | Use |
|---|---|---|
| model comparison across metrics | grouped bars (+ error bars) | `fig_recipes.bar_compare` |
| how a conclusion moves when an assumption moves | tornado / sensitivity bars | `fig_recipes.sensitivity` |
| prediction quality | observed vs predicted + residual panel | `fig_recipes.diagnostics` |
| correlation / score matrix / parameter sweep | annotated heatmap | `fig_recipes.heatmap` |
| spatial distribution (risk, demand, coverage) | coloured scatter map | `fig_recipes.scatter_map` |
| modelling / solving pipeline | framework diagram | `fig_recipes.flowchart` |
| raw data structure | distribution, missingness, coverage | task script + `fig_kit` |
| time series, iteration or scenario curves | line chart with uncertainty band | `fig_kit.py plot` or task script |

A figure set for a full modelling paper normally contains at least one comparison
figure, one validation figure, one sensitivity figure and one framework diagram.
One figure should not do two jobs; two figures should not show the same data in a
different chart type unless a new analytical dimension is added.

## 2. Layout and typography

- Chinese in Song-style fonts, Latin and digits in Times New Roman — `setup()`
  configures this; do not override it.
- Units in every axis label. Decimal precision identical to the paper table.
- Same model = same colour and same legend order in every figure. Beyond colour,
  use line style, marker or hatch so the set survives grayscale printing.
- Multi-panel figures: tag panels a, b, c ... in reading order with
  `fig_kit.panel_labels(axes)`, and give each panel a distinct job.
- Figures are placed at the paper text width (15.9 cm by default). Keep that width
  stable across the set; `save()` warns if content leaves the canvas, which means
  labels would be cropped — enlarge the figure instead of cropping.
- Avoid 3D charts unless geometry is the subject. Avoid full-page single figures
  unless the multi-panel evidence genuinely needs the space.

## 3. Caption pattern

```text
图 X  [what is plotted]. 在 [scenario/data] 下，该图表明 [claim]。
误差线/区间表示 [definition]。数据来源：[file]。
```

Also produce:

```text
正文前置句：[why the reader should inspect this figure]
正文后置解释：[main trend] + [mechanism/reason] + [uncertainty/boundary]
```

## 4. The INDEX ledger

`save()` appends one row per figure to `figures/INDEX.md`:

```text
| 图 | 结论 | 数据来源 | 关键数字 | 脚本 | 正文锚点 | 图注 |
```

`claim` and `source` are required arguments. `numbers`, `anchor` and `caption`
are optional only in the sense that the call still succeeds — `save()` prints a
NOTE naming what is still missing, and the figure is not done until that NOTE is
gone. Keep this file as the single figure inventory; never hand-write rows.

## 5. QA gate — check every item before calling a figure done

- [ ] `fig_kit.py --selftest` passed earlier in this project
- [ ] `save()` raised no `FontCheckError` (no tofu, no CJK+math in one string)
- [ ] `save()` printed no clipping warning
- [ ] every axis has a label and a unit; legend present and not covering data
- [ ] uncertainty visible (error bars, interval band, or residual spread)
- [ ] every number in the figure appears in the script's printed output
- [ ] figure values match the paper's result tables
- [ ] PNG (300 dpi) and PDF both written, plus the INDEX.md row
- [ ] body anchor before the figure and an interpretation paragraph after it
- [ ] terminology, variable names, units and precision match the paper

## 6. Handoff block

Return this so the paper writer can paste it without re-deriving anything:

```text
图 X
正文前置句：...
图注：...
正文后置解释：...
数据来源：...  生成脚本：...  关键数字：...
```
