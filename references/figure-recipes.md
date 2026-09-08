# Recipe reference

All recipes live in `scripts/fig_recipes.py`. Each one calls `fig_kit.setup()` and
`fig_kit.save()` internally, prints the numbers it draws, and writes PNG + PDF +
one `INDEX.md` row. Import them, do not copy them:

```python
import sys; sys.path.insert(0, r"<skill dir>/scripts")
from fig_recipes import bar_compare
```

Every recipe takes `name`, `claim`, `source` (required) and `numbers`, `outdir`
(optional). `claim` is what the figure proves; `source` is the data file.

## bar_compare — model / method comparison

```python
bar_compare(groups=["基线", "主模型", "混合模型"],
            series={"RMSE": [12.4, 8.7, 7.9], "MAE": [9.1, 6.5, 5.9]},
            yerr={"RMSE": [0.6, 0.4, 0.3], "MAE": [0.4, 0.3, 0.2]},   # optional
            ylabel="误差 / 万元", name="fig2_compare",
            claim="主模型在各指标上优于基线", source="outputs/tables/metrics.csv")
```

Series order sets legend order; keep it identical across the figure set. Always
pass `yerr` when the model has uncertainty — hiding it is a red line.

## sensitivity — assumption sweep (tornado)

```python
sensitivity(param_names=["报警延迟 / min", "车队容量 / 辆"],
            low_values=[0.72, 0.68], high_values=[0.88, 0.91],
            metric_label="覆盖率", base_value=0.83, name="fig6_sensitivity",
            claim="扩散速率对覆盖率影响最大", source="outputs/tables/sweep.csv")
```

`low_values`/`high_values` are the metric at the low/high setting of each
parameter — taken from the sweep script's printed output, never retyped.

## diagnostics — validation

```python
diagnostics(observed=y_true, predicted=y_pred, unit="万元",
            name="fig4_diag", claim="预测无系统性偏差",
            source="outputs/tables/validation.csv")
```

Two panels (a: observed vs predicted with the y=x line, b: residuals), and prints
R², RMSE, MAE, n. Use it whenever the model predicts a quantity.

## heatmap — correlation / sweep / score matrix

```python
heatmap(matrix=corr, row_labels=names, col_labels=names,
        cbar_label="相关系数", name="fig1_corr",
        claim="特征间相关性中等", source="outputs/tables/corr.csv")
```

## scatter_map — spatial distribution

```python
scatter_map(x=xs, y=ys, values=risk, xlabel="x / km", ylabel="y / km",
            cbar_label="风险指数", name="fig5_risk",
            claim="风险集中在东南片区", source="outputs/tables/risk.csv")
```

Equal aspect ratio, so the geometry is not distorted.

## flowchart — model / framework diagram

```python
flowchart(nodes=[("data", "数据清洗"), ("feat", "特征工程"), ("model", "主模型"),
                 ("valid", "验证与敏感性"), ("paper", "结论与推广")],
          edges=[("data", "feat"), ("feat", "model"),
                 ("model", "valid"), ("valid", "paper")],
          columns=3, name="fig0_flow", claim="建模流程",
          source="—（框架图，无数据源）")
```

Nodes are laid out on a serpentine grid in list order; consecutive nodes connect
cleanly. Arrows for non-adjacent nodes are routed as elbows.

## Simple CSV charts

```
python fig_kit.py plot --csv data.csv --x year --y rate --yerr err --kind line \
  --title "围堵率随时间变化" --xlabel "年份" --ylabel "围堵率 / %" \
  --claim "围堵率逐年上升" --source "data.csv" --out figures/fig1
```

Integer x columns stay integer (no 2020.5 ticks). `--y` can be repeated for
several series. The command prints every plotted value.

## When no recipe fits

Write a task script that imports `fig_kit` directly — never a second style layer:

```python
import sys; sys.path.insert(0, r"<skill dir>/scripts")
from fig_kit import setup, save, PALETTE, panel_labels
setup()
fig, ax = plt.subplots()
ax.plot(x, y, color=PALETTE["main"], label="主模型")
ax.set_xlabel("时间 t / h"); ax.set_ylabel("围堵率 / %"); ax.legend()
save(fig, "fig3_curve", claim="...", source="...", numbers="...", anchor="...", caption="...")
```
