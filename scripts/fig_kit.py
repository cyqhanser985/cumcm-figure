"""fig_kit.py - the ONLY style and export layer for the cumcm-figure skill.

Design rule: one way to do everything.
  * all rcParams live here (never hand-roll them in a task script);
  * all figures are exported through save() (PNG + vector + one INDEX.md row);
  * every figure is font-checked before it is written, so a tofu figure cannot
    be produced silently.

Usage in a task script
----------------------
    import sys; sys.path.insert(0, r"<skill dir>/scripts")
    from fig_kit import setup, save, PALETTE

    setup()
    fig, ax = plt.subplots()
    ax.plot(x, y, color=PALETTE["main"], label="主模型")
    ax.set_xlabel("时间 t / h"); ax.set_ylabel("围堵率 / %")
    save(fig, "fig3_cordons", claim="四场景围堵方案的空间布局",
         source="outputs/tables/step3_final.csv", numbers="f1=88.2, f2=15")

CLI
---
    python fig_kit.py --selftest                      # must exit 0 before real work
    python fig_kit.py plot --csv d.csv --x year --y rate --kind line \
        --title "围堵率随时间变化" --xlabel "年份" --ylabel "围堵率 / %" \
        --claim "围堵率随年份上升" --source "outputs/tables/d.csv" --out figures/fig1
"""

from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from pathlib import Path

# When stdout/stderr are pipes (e.g. `conda run`, CI, another agent), emit UTF-8 so
# Chinese log lines survive the round trip. A real console keeps its own codec.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure") and not _stream.isatty():
        try:
            _stream.reconfigure(encoding="utf-8")
        except Exception:
            pass

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ft2font import FT2Font
from matplotlib.text import Text

# --- typography -------------------------------------------------------------

SONG_FONTS = ["SimSun", "NSimSun", "STSong", "Songti SC", "Source Han Serif SC",
              "Noto Serif CJK SC", "FZSong"]
CJK_FALLBACK = ["SimHei"]          # used only if no Song-style font exists; warned loudly
LATIN_FONTS = ["Times New Roman", "DejaVu Serif"]

# --- semantic colour roles (keep identical across every figure) --------------

PALETTE = {
    "main": "#0F4D92",       # proposed / main model
    "alt": "#3775BA",        # secondary variant
    "improve": "#4C9A52",    # improvement over baseline
    "baseline": "#9A9A9A",   # baseline / background
    "warn": "#B64342",       # risk, failure, worse-than-baseline
    "accent": "#9A4D8E",
    "neutral": "#CFCECE",
}
HATCHES = ["//", "", "\\\\", "xx", ".."]   # keep series separable in grayscale

CJK_RE = re.compile(r"[\u2e80-\u2fff\u3000-\u303f\u3040-\u30ff\u4e00-\u9fff"
                    r"\u3400-\u4dbf\uf900-\ufaff\uff00-\uffef]")
MATH_RE = re.compile(r"(?<!\\)\$[^$]*\$")
ALIASES = {"serif", "sans-serif", "monospace", "cursive", "fantasy"}


class FontCheckError(RuntimeError):
    """Raised when a figure would render Chinese as tofu boxes."""


def figure_dir() -> Path:
    """Output directory; override with the FIG_DIR environment variable."""
    return Path(os.environ.get("FIG_DIR", "figures"))


def resolve_fonts() -> list[str]:
    """Concrete family names (Latin first, CJK present) for font.family.

    font.family must be a list of CONCRETE names: only then does matplotlib fall
    back per glyph (Latin -> Times, CJK -> SimSun). The "serif"/"sans-serif"
    aliases resolve to a single family and produce tofu for Chinese.
    """
    available = {f.name for f in font_manager.fontManager.ttflist}
    latin = [f for f in LATIN_FONTS if f in available]
    song = [f for f in SONG_FONTS if f in available]
    if song:
        return latin + song
    fallback = [f for f in CJK_FALLBACK if f in available]
    if fallback:
        print("[fig_kit] WARNING: no Song-style CJK font found; falling back to "
              f"{fallback}. This violates the paper font contract.", file=sys.stderr)
        return latin + fallback
    print("[fig_kit] WARNING: no CJK font found at all; Chinese will be tofu.",
          file=sys.stderr)
    return latin


def setup(base_fontsize: float = 7.5, dpi: int = 300,
          width_cm: float = 15.9, height_cm: float = 9.0) -> list[str]:
    """Apply the paper-grade rcParams. Call once before creating any figure.

    Defaults are sized for a CUMCM A4 text block (15.9 cm wide). Width is exact
    (no tight-bbox cropping) so every figure keeps the same physical width and
    therefore the same effective font size in the paper.
    """
    families = resolve_fonts()
    mpl.rcParams.update({
        "font.family": families,
        "axes.unicode_minus": False,
        "pdf.fonttype": 42,          # embed real fonts (editable in Word/LaTeX)
        "ps.fonttype": 42,
        "svg.fonttype": "none",      # keep SVG text as text, not outlines
        "savefig.dpi": dpi,
        "savefig.bbox": None,        # exact width; clipping is checked in save()
        "savefig.facecolor": "white",
        "figure.dpi": 150,
        "figure.figsize": (width_cm / 2.54, height_cm / 2.54),
        "figure.facecolor": "white",
        "font.size": base_fontsize,
        "axes.titlesize": base_fontsize + 0.5,
        "axes.labelsize": base_fontsize,
        "xtick.labelsize": base_fontsize - 0.5,
        "ytick.labelsize": base_fontsize - 0.5,
        "legend.fontsize": base_fontsize - 0.5,
        "legend.frameon": False,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": ":",
        "grid.linewidth": 0.6,
        "lines.linewidth": 1.2,
        "lines.markersize": 3.5,
        "errorbar.capsize": 2.0,
        # reserve room for labels so the default size does not clip them
        "figure.subplot.left": 0.13,
        "figure.subplot.right": 0.97,
        "figure.subplot.bottom": 0.17,
        "figure.subplot.top": 0.93,
    })
    return families


# --- font checking ----------------------------------------------------------

def _effective_families() -> tuple[list[str], bool]:
    """Families matplotlib will actually use, and whether an alias is in play."""
    fam = mpl.rcParams["font.family"]
    fams = [fam] if isinstance(fam, str) else list(fam)
    if len(fams) == 1 and fams[0] in ALIASES:
        # an alias resolves to a single family: no per-glyph fallback
        return list(mpl.rcParams[f"font.{fams[0]}"])[:1], True
    return fams, False


def _coverage(families: list[str]):
    fonts = []
    for fam in families:
        try:
            path = font_manager.findfont(
                font_manager.FontProperties(family=[fam]), fallback_to_default=False)
            fonts.append((fam, FT2Font(path)))
        except Exception:
            continue
    return fonts


def check_fonts(*texts: str) -> list[str]:
    """Return a list of rendering problems for these strings ([] means safe).

    Catches the two failures that produced broken deliverables:
      1. an alias font.family / missing CJK glyph -> tofu boxes (warned by mpl);
      2. CJK and $...$ in one string -> mathtext tofu, which matplotlib does NOT
         warn about, so it must be caught here.
    """
    families, is_alias = _effective_families()
    fonts = _coverage(families)
    problems: list[str] = []
    if is_alias:
        problems.append(
            f"font.family is an alias resolving to {families[0]!r}: matplotlib does "
            "not fall back per glyph, so CJK text will be tofu. Use setup().")
    if not fonts:
        problems.append(f"no usable font resolved from font.family={families!r}")
        return problems

    seen = set()

    def add(msg: str) -> None:
        if msg not in seen:
            seen.add(msg)
            problems.append(msg)

    for text in texts:
        if not text:
            continue
        if MATH_RE.search(text) and CJK_RE.search(text):
            add(f"CJK and $...$ in one string (mathtext tofu, silent): {text[:30]!r} "
                "-> draw the Chinese and the formula as two separate text() calls")
        for ch in text:
            if CJK_RE.match(ch) and not any(f.get_char_index(ord(ch)) for _, f in fonts):
                add(f"no font in {[n for n, _ in fonts]} has {ch!r} (U+{ord(ch):04X}); "
                    "install a Song-style font or fix font.family")
                break
    return problems


def _clipping_report(fig) -> list[str]:
    """Report artists that fall outside the canvas (would be cropped)."""
    try:
        fig.canvas.draw()
        tb = fig.get_tightbbox(fig.canvas.get_renderer())
        w, h = fig.get_size_inches()
    except Exception:
        return []
    pad = 0.02
    if tb.x0 < -pad or tb.y0 < -pad or tb.x1 > w + pad or tb.y1 > h + pad:
        return [f"content bbox {tuple(round(v, 2) for v in tb.bounds)} leaves the "
                f"{w:.2f}x{h:.2f} in canvas; enlarge the figure or shorten labels"]
    return []


def panel_labels(axes, labels="abc", **kwargs) -> None:
    """Tag panels a, b, c ... in reading order (required for multi-panel figures)."""
    for ax, tag in zip(list(axes), labels):
        ax.set_title(f"{tag}. " + (ax.get_title() or ""), loc="left", **kwargs)


# --- export -----------------------------------------------------------------

INDEX_HEADER = ("| 图 | 结论 | 数据来源 | 关键数字 | 脚本 | 正文锚点 | 图注 |\n"
                "|---|---|---|---|---|---|---|\n")


def _cell(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def _append_index(out: Path, name: str, claim: str, source: str, numbers: str,
                  anchor: str, caption: str, script: str) -> None:
    idx = out / "INDEX.md"
    if not idx.exists():
        idx.write_text(INDEX_HEADER, encoding="utf-8")
    row = (f"| `{name}.png` | {_cell(claim)} | {_cell(source)} | {_cell(numbers)} | "
           f"{_cell(script)} | {_cell(anchor)} | {_cell(caption)} |\n")
    with idx.open("a", encoding="utf-8") as fh:
        fh.write(row)
    missing = [k for k, v in (("关键数字", numbers), ("正文锚点", anchor),
                              ("图注", caption)) if not v]
    if missing:
        print(f"[fig_kit] NOTE: INDEX row for {name} still lacks {'、'.join(missing)} "
              "-> fill them before the figure is counted as done.", file=sys.stderr)


def save(fig, name: str, claim: str, source: str, numbers: str = "",
         anchor: str = "", caption: str = "", script: str = "",
         formats=("png", "pdf"), outdir=None, width_cm: float | None = None,
         strict: bool = True):
    """Font-check, write PNG + vector, append one INDEX.md row, close the figure.

    claim and source are required: a figure without a claim and a data source is
    decoration. Raises FontCheckError when the figure would contain tofu.
    """
    if width_cm:
        w, h = fig.get_size_inches()
        fig.set_size_inches(width_cm / 2.54, h * (width_cm / 2.54) / w)

    out = Path(outdir) if outdir else figure_dir()
    out.mkdir(parents=True, exist_ok=True)

    texts = [t.get_text() for t in fig.findobj(Text) if t.get_text()]
    problems = check_fonts(*texts)
    if problems:
        msg = "font check failed:\n  - " + "\n  - ".join(problems)
        if strict:
            plt.close(fig)
            raise FontCheckError(msg)
        print("[fig_kit] WARNING " + msg, file=sys.stderr)

    for issue in _clipping_report(fig):
        print(f"[fig_kit] WARNING {issue}", file=sys.stderr)

    paths = []
    for ext in formats:
        path = out / f"{name}.{ext}"
        fig.savefig(path)
        paths.append(path)
    plt.close(fig)

    _append_index(out, name, claim, source, numbers, anchor, caption,
                  script or (Path(sys.argv[0]).name if sys.argv and sys.argv[0] else ""))
    print("[fig_kit] saved " + ", ".join(str(p) for p in paths))
    return paths


# --- self test --------------------------------------------------------------

BAD_CONFIGS = {
    "sans-serif alias with a Latin font first": {
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Microsoft YaHei"]},
    "serif alias with Times first": {
        "font.family": "serif",
        "font.serif": ["Times New Roman", "SimSun", "STSong", "DejaVu Serif"]},
}


def selftest(outdir=None) -> Path:
    """Verify the font stack AND the detector. Raises SystemExit(1) on failure."""
    families = setup()
    failures: list[str] = []

    good = check_fonts("中文渲染自检：围堵污染区节点数", "RMSE / 万元", r"$f_2=\sum_k z_k$")
    if good:
        failures.append("the configured font stack is not CJK-safe: " + "; ".join(good))

    for label, cfg in BAD_CONFIGS.items():
        with mpl.rc_context(cfg):
            if not check_fonts("围堵区域"):
                failures.append(f"detector missed a known-broken stack ({label})")

    with mpl.rc_context():
        if not check_fonts(r"围堵区域 $f_2=\sum_k z_k$ 与中文同串"):
            failures.append("detector missed CJK + math in one string")

    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    ax.axis("off")
    ax.text(0.02, 0.92, "(1) CJK must render as Song-style glyphs:", fontsize=9, color="dimgrey")
    ax.text(0.02, 0.74, "中文渲染自检：围堵污染区节点数", fontsize=12)
    ax.text(0.02, 0.56, "(2) Latin/digits must render as Times New Roman 1234.5",
            fontsize=9, color="dimgrey")
    ax.text(0.02, 0.40, "(3) Chinese and formula as TWO text calls - both OK:",
            fontsize=9, color="dimgrey")
    ax.text(0.02, 0.24, "围堵区域", fontsize=11)
    ax.text(0.22, 0.24, r"$f_2=\sum_k z_k$", fontsize=11)
    ax.text(0.02, 0.02, "font.family = " + str(families), fontsize=6, color="dimgrey")
    out = Path(outdir) if outdir else figure_dir()
    out.mkdir(parents=True, exist_ok=True)
    path = out / "_font_selftest.png"
    fig.savefig(path, dpi=mpl.rcParams["savefig.dpi"])
    plt.close(fig)

    print(f"[fig_kit] self-test image: {path}")
    if failures:
        print("[fig_kit] SELFTEST FAILED:")
        for f in failures:
            print("  - " + f)
        raise SystemExit(1)
    print("[fig_kit] SELFTEST PASSED: font stack is CJK-safe and the detector works.")
    print(f"[fig_kit] font.family = {families}")
    return path


# --- simple CSV CLI ---------------------------------------------------------

def _read_csv(path: str) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _floats(values: list[str]) -> list[float] | None:
    try:
        return [float(v) for v in values]
    except (TypeError, ValueError):
        return None


def _ints(values: list[str]) -> list[int] | None:
    try:
        return [int(v) for v in values]
    except (TypeError, ValueError):
        return None


def _cmd_plot(args) -> int:
    rows = _read_csv(args.csv)
    if not rows:
        raise SystemExit(f"{args.csv} contains no rows")
    columns = rows[0].keys()
    for col in [args.x, *args.y] + ([args.yerr] if args.yerr else []):
        if col not in columns:
            raise SystemExit(f"column {col!r} not found; available: {', '.join(columns)}")

    x_raw = [r[args.x] for r in rows]
    x_int, x_float = _ints(x_raw), _floats(x_raw)
    if x_int is not None and args.kind != "bar":
        x, xlabels, categorical = list(range(len(x_raw))), x_raw, False
    elif x_float is not None and args.kind != "bar":
        x, xlabels, categorical = x_float, None, False
    else:
        x, xlabels, categorical = list(range(len(x_raw))), x_raw, True

    series = []
    for col in args.y:
        values = _floats([r[col] for r in rows])
        if values is None:
            raise SystemExit(f"column {col!r} must be numeric")
        series.append((col, values))
    errs = None
    if args.yerr:
        errs = _floats([r[args.yerr] for r in rows])
        if errs is None:
            raise SystemExit(f"column {args.yerr!r} must be numeric")

    setup()
    fig, ax = plt.subplots()
    colors = [PALETTE["main"], PALETTE["alt"], PALETTE["improve"], PALETTE["warn"]]
    if args.kind == "bar":
        width = 0.8 / len(series)
        for i, (label, values) in enumerate(series):
            offset = (i - (len(series) - 1) / 2) * width
            ax.bar([xi + offset for xi in x], values, width * 0.9, label=label,
                   yerr=errs, color=colors[i % len(colors)], edgecolor="black",
                   linewidth=0.8, hatch=HATCHES[i % len(HATCHES)])
    else:
        for i, (label, values) in enumerate(series):
            style = dict(color=colors[i % len(colors)], label=label)
            if args.kind == "line":
                ax.plot(x, values, marker="o", **style)
            else:
                ax.errorbar(x, values, yerr=errs, fmt="o", **style)
    if xlabels is not None and (categorical or len(series) > 0):
        ax.set_xticks(x)
        ax.set_xticklabels(xlabels, rotation=30 if categorical else 0,
                           ha="right" if categorical else "center")
    ax.set_title(args.title)
    ax.set_xlabel(args.xlabel or args.x)
    ax.set_ylabel(args.ylabel or args.y[0])
    if len(series) > 1:
        ax.legend()
    ax.grid(True, axis="y")

    out = Path(args.out)
    numbers = "; ".join(
        f"{label}: " + ", ".join(f"{v:g}" for v in values) for label, values in series)
    print("[fig_kit] plotted values (copy numbers from HERE, never retype them):")
    print(f"  x = {xlabels if xlabels is not None else x}")
    print(f"  {numbers}")

    save(fig, out.stem, claim=args.claim, source=args.source, numbers=numbers,
         anchor=args.anchor, caption=args.caption, outdir=out.parent or None)
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--selftest", action="store_true",
                        help="verify the font stack and the tofu detector")
    sub = parser.add_subparsers(dest="cmd")
    p = sub.add_parser("plot", help="plot columns from a CSV through fig_kit styling")
    p.add_argument("--csv", required=True)
    p.add_argument("--x", required=True)
    p.add_argument("--y", action="append", required=True, help="repeatable: several series")
    p.add_argument("--yerr", help="error-bar column (keeps uncertainty visible)")
    p.add_argument("--kind", choices=["line", "bar", "scatter"], default="line")
    p.add_argument("--title", default="")
    p.add_argument("--xlabel", default="")
    p.add_argument("--ylabel", default="")
    p.add_argument("--out", required=True, help="output path without extension")
    p.add_argument("--claim", required=True, help="what this figure proves")
    p.add_argument("--source", required=True, help="source data file")
    p.add_argument("--numbers", default="", help="key numbers (printed by the script)")
    p.add_argument("--anchor", default="", help="body sentence that introduces the figure")
    p.add_argument("--caption", default="", help="caption text")
    args = parser.parse_args(argv)

    if args.selftest:
        selftest()
        return 0
    if args.cmd == "plot":
        return _cmd_plot(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
