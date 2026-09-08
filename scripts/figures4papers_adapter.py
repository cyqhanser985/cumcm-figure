#!/usr/bin/env python3
"""Index a local figures4papers clone as a STYLE REFERENCE (no code is copied).

This adapter has exactly one job: point an agent at upstream demo scripts that
match a figure pattern it already wants, and map each pattern to a recipe in
fig_recipes.py. It never generates plotting code and never vendors upstream
sources or images.

    python figures4papers_adapter.py index --repo <path to figures4papers>
    python figures4papers_adapter.py index --repo <path> --output references/f4p-index.md

If the clone does not exist, the command prints SKIPPED and exits 0: the clone is
optional and its absence must not look like a failure.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# upstream demo name -> (pattern, what to use in this skill)
PATTERNS = [
    (("bar", "comparison", "ablation", "brute", "correctness"),
     "grouped bars", "fig_recipes.bar_compare (add yerr to keep uncertainty visible)"),
    (("trend", "posttraining", "line"),
     "trend / line", "fig_recipes has no wrapper: use fig_kit.setup() + ax.plot"),
    (("radar",),
     "radar / polar", "no recipe: hand-roll polar axes, then fig_kit.save()"),
    (("heat", "sweep", "manifold"),
     "heatmap", "fig_recipes.heatmap"),
    (("concept", "idea", "illustration"),
     "concept / schematic", "fig_recipes.flowchart"),
    (("trajectory",),
     "trajectory", "fig_recipes.scatter_map"),
]


def classify(script_name: str) -> tuple[str, str]:
    low = script_name.lower()
    for keys, pattern, recipe in PATTERNS:
        if any(k in low for k in keys):
            return pattern, recipe
    return "other", "custom script (still export through fig_kit.save)"


def index_repo(repo: Path) -> str:
    rows = []
    for project in sorted(p for p in repo.glob("figure_*") if p.is_dir()):
        for script in sorted(project.glob("*.py")):
            # the pattern usually lives in the folder name (figure_*), not the script
            pattern, recipe = classify(f"{project.name} {script.name}")
            outputs = []
            figure_dir = project / "figures"
            if figure_dir.exists():
                outputs = [p.name for p in sorted(figure_dir.iterdir()) if p.is_file()]
            rows.append((project.name, script.name, pattern, recipe, len(outputs),
                         ", ".join(outputs[:3])))
    lines = ["# figures4papers demo index (style reference only)", "",
             f"Repository: `{repo}`", ""]
    lines.append("| Project | Script | Pattern | Use instead | Outputs | Example outputs |")
    lines.append("|---|---|---|---|---:|---|")
    if rows:
        for project, script, pattern, recipe, count, examples in rows:
            lines.append(f"| {project} | {script} | {pattern} | {recipe} | {count} | {examples} |")
    else:
        lines.append("| n/a | n/a | no `figure_*/*.py` demos found | n/a | 0 |  |")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("index", help="list upstream demos and the local recipe to use")
    p.add_argument("--repo", required=True, help="path to a local figures4papers clone")
    p.add_argument("--output", help="also write the table to this Markdown path")
    args = ap.parse_args()

    repo = Path(args.repo)
    if not repo.exists():
        print(f"SKIPPED: {repo} does not exist. The clone is optional; "
              "use fig_recipes.py instead and continue.")
        return 0
    text = index_repo(repo)
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
