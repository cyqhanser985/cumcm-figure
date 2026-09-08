# figures4papers adapter

Upstream style reference, used **only** when the user asks for figures4papers /
Nature-style visuals or wants to see polished multi-panel matplotlib examples.

## Source boundary

- Upstream repository: https://github.com/ChenLiu-1996/figures4papers
- Demo folders: `figure_*`; upstream skill folder: `scientific-figure-making/`
- Nothing from upstream is vendored: no source code, no images, no paper artwork.
  Use them as style reference; attribute when a design materially follows an
  upstream example.

## What to borrow (concepts only)

- top/right spines off, generous white space, dynamic y-range;
- semantic colour roles: blue = proposed method, green = improvement,
  red = risk/contrast, grey = baseline;
- black bar edges and hatching so the figure survives grayscale printing;
- wide canvases for multi-metric comparisons; a dedicated legend panel instead of
  a legend that covers data;
- vector export with editable text.

Adapt typography to CUMCM: Song-style Chinese + Times New Roman Latin. The upstream
sans-serif default is wrong for this paper style.

## Command

```
<interpreter> <skill dir>/scripts/figures4papers_adapter.py index --repo <clone path>
```

It prints a table of upstream demos with the matching local recipe. If the clone
does not exist it prints `SKIPPED` and exits 0 — the clone is optional, so keep
going with `fig_recipes.py`.

The adapter does not generate plotting code. The local implementation of every
pattern is in `fig_recipes.py`; see `figure-recipes.md`.

## Pattern map

| Upstream pattern | Local implementation |
|---|---|
| grouped / comparison / ablation bars | `fig_recipes.bar_compare` |
| trend / line panels | `fig_kit.setup()` + `ax.plot` |
| heatmap / sweep / manifold | `fig_recipes.heatmap` |
| concept / idea schematic | `fig_recipes.flowchart` |
| trajectory | `fig_recipes.scatter_map` |
| radar / polar | no recipe — hand-roll polar axes, export with `fig_kit.save()` |

## QA before shipping a figures4papers-style figure

- the claim is in the caption and is actually supported by the plotted data;
- axes carry units; the main method keeps one colour across the whole set;
- baselines stay distinguishable in grayscale;
- labels and legends are readable at 15.9 cm width;
- Chinese uses the `setup()` font stack; exported vector text is still text;
- the paper introduces the figure before it appears and interprets it after.
