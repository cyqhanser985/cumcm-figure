"""fig_recipes.py - ready-made figure families for the cumcm-figure skill.

Every recipe goes through fig_kit.setup()/save(), so styling, font checking,
export (PNG + PDF) and the INDEX.md row are identical for all of them.
Every recipe prints the numbers it draws; copy numbers from that output only.

Import one and fill in your data:

    import sys; sys.path.insert(0, r"<skill dir>/scripts")
    from fig_recipes import bar_compare

    bar_compare(
        groups=["基线", "主模型", "混合模型"],
        series={"RMSE": [12.4, 8.7, 7.9], "MAE": [9.1, 6.5, 5.9]},
        ylabel="误差 / 万元",
        name="fig2_model_compare",
        claim="主模型在所有指标上优于基线",
        source="outputs/tables/model_metrics.csv",
    )
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from fig_kit import HATCHES, PALETTE, panel_labels, save, setup


def _prep(name: str, claim: str, source: str, numbers: str, outdir):
    setup()
    return dict(name=name, claim=claim, source=source, numbers=numbers, outdir=outdir)


def bar_compare(groups, series, ylabel, name, claim, source, numbers="",
                yerr=None, outdir=None):
    """Grouped bars with optional error bars and grayscale-safe hatches.

    groups: category labels; series: {series_label: values}; yerr: {series_label: errors}
    """
    import matplotlib.pyplot as plt

    setup()
    labels = list(series)
    x = np.arange(len(groups))
    width = 0.8 / len(labels)
    colors = [PALETTE["baseline"], PALETTE["main"], PALETTE["improve"], PALETTE["alt"]]
    fig, ax = plt.subplots()
    for i, key in enumerate(labels):
        values = np.asarray(series[key], dtype=float)
        err = np.asarray(yerr[key], dtype=float) if yerr else None
        offset = (i - (len(labels) - 1) / 2) * width
        ax.bar(x + offset, values, width * 0.9, label=key, yerr=err, capsize=2,
               color=colors[i % len(colors)], edgecolor="black", linewidth=0.8,
               hatch=HATCHES[i % len(HATCHES)])
    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    ax.set_ylabel(ylabel)
    ax.legend(ncol=len(labels))
    ax.grid(True, axis="y")
    for key in labels:
        print(f"[recipe] {key} = " + ", ".join(f"{v:g}" for v in series[key]))
    numbers = numbers or "; ".join(
        f"{k}: " + ", ".join(f"{v:g}" for v in series[k]) for k in labels)
    return save(fig, **_prep(name, claim, source, numbers, outdir))


def sensitivity(param_names, low_values, high_values, metric_label, base_value,
                name, claim, source, numbers="", outdir=None):
    """Tornado plot: how a key metric moves when one assumption moves.

    low_values/high_values are the metric values at the low/high setting of each
    parameter (the script that produced them must have printed them).
    """
    import matplotlib.pyplot as plt

    setup()
    low = np.asarray(low_values, dtype=float)
    high = np.asarray(high_values, dtype=float)
    y = np.arange(len(param_names))
    span = float(max(high.max(), base_value) - min(low.min(), base_value)) or 1.0
    pad = 0.14 * span
    fig, ax = plt.subplots()
    for i, (lo, hi) in enumerate(zip(low, high)):
        left, right = min(lo, hi), max(lo, hi)
        ax.barh(i, right - left, left=left, height=0.5, color=PALETTE["alt"],
                edgecolor="black", linewidth=0.8)
        ax.text(left - 0.015 * span, i, f"{left:g}", va="center", ha="right",
                fontsize=6.5)
        ax.text(right + 0.015 * span, i, f"{right:g}", va="center", ha="left",
                fontsize=6.5)
    ax.set_xlim(min(low.min(), base_value) - pad, max(high.max(), base_value) + pad)
    ax.axvline(base_value, color=PALETTE["warn"], linewidth=1.0, linestyle="--",
               label=f"基准 {base_value:g}")
    ax.set_yticks(y)
    ax.set_yticklabels(param_names)
    ax.set_ylim(-0.6, len(param_names) - 0.4)
    ax.legend(loc="lower right")
    ax.set_xlabel(metric_label)
    ax.grid(True, axis="x")
    for p, lo, hi in zip(param_names, low, high):
        print(f"[recipe] {p}: {lo:g} .. {hi:g} (基准 {base_value:g})")
    numbers = numbers or f"基准 {base_value:g}; " + "; ".join(
        f"{p}: {lo:g}~{hi:g}" for p, lo, hi in zip(param_names, low, high))
    return save(fig, **_prep(name, claim, source, numbers, outdir))


def diagnostics(observed, predicted, unit, name, claim, source, numbers="",
                outdir=None):
    """Two-panel validation figure: observed vs predicted, and residuals."""
    import matplotlib.pyplot as plt

    setup()
    obs = np.asarray(observed, dtype=float)
    pred = np.asarray(predicted, dtype=float)
    resid = pred - obs
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((obs - obs.mean()) ** 2)) or 1.0
    r2 = 1 - ss_res / ss_tot
    rmse = float(np.sqrt(np.mean(resid ** 2)))
    mae = float(np.mean(np.abs(resid)))
    fig, axes = plt.subplots(1, 2, figsize=(6.26, 3.2))
    lo = float(min(obs.min(), pred.min()))
    hi = float(max(obs.max(), pred.max()))
    axes[0].plot([lo, hi], [lo, hi], color=PALETTE["baseline"], linestyle="--",
                 linewidth=1.0, label="理想 y=x")
    axes[0].scatter(obs, pred, s=12, color=PALETTE["main"], edgecolor="black",
                    linewidth=0.3, label="样本")
    axes[0].set_xlabel(f"观测值 / {unit}")
    axes[0].set_ylabel(f"预测值 / {unit}")
    axes[0].legend()
    axes[1].axhline(0, color=PALETTE["baseline"], linestyle="--", linewidth=1.0)
    axes[1].scatter(pred, resid, s=12, color=PALETTE["alt"], edgecolor="black",
                    linewidth=0.3)
    axes[1].set_xlabel(f"预测值 / {unit}")
    axes[1].set_ylabel(f"残差 / {unit}")
    panel_labels(axes)
    fig.tight_layout()
    print(f"[recipe] R2 = {r2:.4f}, RMSE = {rmse:.4g}, MAE = {mae:.4g}, n = {len(obs)}")
    numbers = numbers or f"R2={r2:.4f}, RMSE={rmse:.4g}, MAE={mae:.4g}, n={len(obs)}"
    return save(fig, **_prep(name, claim, source, numbers, outdir))


def heatmap(matrix, row_labels, col_labels, cbar_label, name, claim, source,
            numbers="", fmt="{:.2f}", outdir=None):
    """Annotated matrix (correlation, parameter sweep, confusion counts)."""
    import matplotlib.pyplot as plt

    setup()
    m = np.asarray(matrix, dtype=float)
    fig, ax = plt.subplots(figsize=(4.6, 3.8))
    im = ax.imshow(m, cmap="YlGnBu")
    ax.set_xticks(np.arange(len(col_labels)), col_labels, rotation=30, ha="right")
    ax.set_yticks(np.arange(len(row_labels)), row_labels)
    lo, hi = float(np.nanmin(m)), float(np.nanmax(m))
    span = (hi - lo) or 1.0
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            ax.text(j, i, fmt.format(m[i, j]), ha="center", va="center", fontsize=6.5,
                    color="white" if m[i, j] > lo + 0.6 * span else "black")
    ax.grid(False)
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label(cbar_label)
    cbar.ax.tick_params(labelsize=6.5)
    fig.tight_layout()
    print("[recipe] matrix =\n" + np.array2string(m, precision=3))
    numbers = numbers or f"min={lo:g}, max={hi:g}"
    return save(fig, **_prep(name, claim, source, numbers, outdir))


def scatter_map(x, y, values, xlabel, ylabel, cbar_label, name, claim, source,
                numbers="", outdir=None):
    """Spatial scatter: positions coloured by a scalar (risk, density, demand)."""
    import matplotlib.pyplot as plt

    setup()
    xs = np.asarray(x, dtype=float)
    ys = np.asarray(y, dtype=float)
    vs = np.asarray(values, dtype=float)
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    sc = ax.scatter(xs, ys, c=vs, s=18, cmap="YlOrRd", edgecolor="black", linewidth=0.3)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_aspect("equal", adjustable="datalim")
    cbar = fig.colorbar(sc, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label(cbar_label)
    cbar.ax.tick_params(labelsize=6.5)
    fig.tight_layout()
    print(f"[recipe] n = {len(xs)}, {cbar_label}: min={vs.min():g}, "
          f"median={np.median(vs):g}, max={vs.max():g}")
    numbers = numbers or f"n={len(xs)}, min={vs.min():g}, max={vs.max():g}"
    return save(fig, **_prep(name, claim, source, numbers, outdir))


def flowchart(nodes, edges, name, claim, source, numbers="", columns=3,
              outdir=None):
    """Model/framework diagram: nodes laid out on a grid, arrows for the flow.

    nodes: [(key, label)] in reading order; edges: [(from_key, to_key)].
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    setup()
    margin, gap_x, gap_y, box_h = 0.04, 0.06, 0.10, 0.16
    box_w = (1 - 2 * margin - (columns - 1) * gap_x) / columns
    rows = (len(nodes) + columns - 1) // columns
    order = {key: i for i, (key, _) in enumerate(nodes)}
    pos = {}
    for i, (key, _) in enumerate(nodes):
        r, c = divmod(i, columns)
        if r % 2:                       # serpentine: odd rows run right-to-left
            c = columns - 1 - c
        pos[key] = (margin + c * (box_w + gap_x),
                    margin + (rows - 1 - r) * (box_h + gap_y))
    total_h = rows * box_h + (rows - 1) * gap_y + 2 * margin
    fig, ax = plt.subplots(figsize=(6.26, max(2.2, 6.26 * total_h)))
    ax.set_axis_off()
    for key, label in nodes:
        x0, y0 = pos[key]
        ax.add_patch(FancyBboxPatch(
            (x0, y0), box_w, box_h, boxstyle="round,pad=0.010,rounding_size=0.02",
            linewidth=0.9, edgecolor="black", facecolor=PALETTE["neutral"]))
        ax.text(x0 + box_w / 2, y0 + box_h / 2, label, ha="center", va="center",
                fontsize=7)
    for src, dst in edges:
        if src not in pos or dst not in pos:
            raise ValueError(f"edge {src}->{dst} references an unknown node")
        sx, sy = pos[src]
        dx, dy = pos[dst]
        if abs(sy - dy) < 1e-9:                                  # same row
            if dx > sx:
                start, end = (sx + box_w, sy + box_h / 2), (dx, dy + box_h / 2)
            else:
                start, end = (sx, sy + box_h / 2), (dx + box_w, dy + box_h / 2)
            conn = "arc3,rad=0.0"
        elif abs(sx - dx) < 1e-9:                                # same column
            if dy < sy:
                start, end = (sx + box_w / 2, sy), (dx + box_w / 2, dy + box_h)
            else:
                start, end = (sx + box_w / 2, sy + box_h), (dx + box_w / 2, dy)
            conn = "arc3,rad=0.0"
        else:                                                    # elbow: down, then across
            start = (sx + box_w / 2, sy)
            end = (dx + box_w / 2, dy + box_h)
            conn = "angle,angleA=-90,angleB=90,rad=6"
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=8,
                                     linewidth=0.9, color="black",
                                     connectionstyle=conn, shrinkA=0, shrinkB=0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, total_h)
    print(f"[recipe] {len(nodes)} nodes, {len(edges)} edges")
    numbers = numbers or f"节点 {len(nodes)} 个, 边 {len(edges)} 条"
    return save(fig, **_prep(name, claim, source, numbers, outdir))
