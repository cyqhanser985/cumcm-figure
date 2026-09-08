# CUMCM Figure (数模学术绘图自动化套件)

面向全国大学生数学建模竞赛（CUMCM）及科研论文的高质量宋体学术图表规范与自动化 Python 工具集，同时支持作为各类 AI Agent（DSH、Google Antigravity、Claude Code、Cursor 等）的通用专用技能（Skill）。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.8+](https://img.shields.io/badge/Python-3.8+-brightgreen.svg)]()
[![Matplotlib](https://img.shields.io/badge/Matplotlib-Supported-orange.svg)]()
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-Ready-purple.svg)]()

---

## 🌟 核心理念与五条硬核准则

> **“图表是论点的载体。”**  
> 每张图必须包含：**论点（Claim）、数据来源（Source）、生成脚本（Script）、正文锚点（Body Anchor）以及规范图注（Caption）**。

1. **样式统一由 `fig_kit` 托管**：统一调用 `setup()` 初始化。禁止在任务脚本中自行随手拼凑 `rcParams`，严禁设置 `font.family = "serif"` 或 `"sans-serif"` 等泛别名（会导致 matplotlib 中止逐字形回退，造成中文字符全部变成豆腐块 $\square$）。
2. **导出唯一入口 `save()`**：自动逐字检查文本对象字形有效性、输出 300 DPI PNG 与可编辑矢量 PDF，并向 `figures/INDEX.md` 自动追加一行台账记录。若检测到豆腐块将直接抛出异常阻断。
3. **禁止中文与公式 `$...$` 混合在单个字符串中**：Matplotlib 的 Mathtext 解析器不包含中文字库且不会发出警告（中文会被静默替换为豆腐块）。中文说明与数学公式必须分作两个独立的文本调用渲染。
4. **数字严禁手动重抄**：所有图表上的数值均应来源于脚本计算与打印的标准输出，杜绝人为抄写误差。
5. **无论点与数据源不绘图**：没有明确论点（Claim）和真实数据源（Source）的图表只是单纯的装饰，`save()` 会强制校验这两项核心元数据。

---

## 📂 仓库结构

```text
cumcm-figure/
├── SKILL.md                          # Agent Skill 核心指令定义文件
├── README.md                         # 项目使用与配置说明文档
├── LICENSE                           # MIT 开源许可证
├── .gitignore
├── agents/
│   └── openai.yaml                   # 兼容 OpenAI / UI 展示的 Skill 声明
├── references/
│   ├── figure-recipes.md             # 预设图表族使用手册与示例代码
│   ├── figure-standards.md           # 绘图规范、排版排版要求与质量验收清单 (QA Gate)
│   ├── figures4papers-adapter.md     # figures4papers / Nature 级学术视觉适配指南
│   └── paper-writing-profile.md      # CUMCM 中文长文排版与写作约束配置（25-30页合同）
└── scripts/
    ├── fig_kit.py                    # 核心样式与导出底座、字库自检器与 CLI 工具
    ├── fig_recipes.py                # 六大常见数模图表预设族函数库
    └── figures4papers_adapter.py     # 外部高阶图表模式映射与检索脚本
```

---

## 🚀 快速上手

### 1. 字体与渲染环境自检

在绘制任何图表前，首先运行自检脚本：

```bash
python scripts/fig_kit.py --selftest
```

当输出 `[fig_kit] SELFTEST PASSED: font stack is CJK-safe and the detector works.` 且退出码为 0 时，说明当前环境的宋体中文字库、Times New Roman 英文字体以及豆腐块拦截器已完全就绪。

### 2. 六大常用数模图表族 (`fig_recipes.py`)

可以直接在 Python 脚本中导入预设族函数，开箱即用：

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "scripts"))

from fig_recipes import bar_compare, sensitivity, diagnostics, heatmap, scatter_map, flowchart
```

#### ① 模型性能对比柱状图 (`bar_compare`)
适用于多个模型/算法在多项指标上的横向对比。自动适配黑白灰度打印的黑边与斜线纹理（Hatch），支持置信区间/误差棒（Error bars）。

```python
bar_compare(
    groups=["基线模型", "主模型", "混合集成模型"],
    series={"RMSE": [12.4, 8.7, 7.9], "MAE": [9.1, 6.5, 5.9]},
    yerr={"RMSE": [0.6, 0.4, 0.3], "MAE": [0.4, 0.3, 0.2]},
    ylabel="误差 / 万元",
    name="fig2_compare",
    claim="主模型在各指标上优于基线",
    source="outputs/tables/metrics.csv"
)
```

#### ② 假设扰动与敏感性龙卷风图 (`sensitivity`)
清晰展示关键参数变动时对目标指标的影响幅度（Tornado plot），自带基准竖线与两端端点标值。

```python
sensitivity(
    param_names=["报警延迟 / min", "车队容量 / 辆", "扩散系数 / %"],
    low_values=[0.72, 0.68, 0.79],
    high_values=[0.88, 0.91, 0.85],
    metric_label="覆盖率",
    base_value=0.83,
    name="fig6_sensitivity",
    claim="扩散速率对覆盖率影响最大",
    source="outputs/tables/sweep.csv"
)
```

#### ③ 模型预测与残差双面板验证图 (`diagnostics`)
包含左侧的 $y=x$ 观测-预测对比以及右侧的残差散点分布图，并自动打印与记录 $R^2$、RMSE、MAE 和样本数。

```python
diagnostics(
    observed=y_true,
    predicted=y_pred,
    unit="万元",
    name="fig4_diag",
    claim="预测无系统性偏差",
    source="outputs/tables/validation.csv"
)
```

#### ④ 相关性 / 参数网格热力图 (`heatmap`)
自动根据背景色深浅反转文字颜色，数值精确标注，附带色彩条（Colorbar）。

#### ⑤ 空间散点地图 (`scatter_map`)
等比例几何布局，杜绝空间形变失真，按指标数值进行热力梯度着色。

#### ⑥ 建模求解全流程框架图 (`flowchart`)
基于蛇形网格（Serpentine Grid）自动计算连接肘线与箭头，告别繁琐的手动排版，输出规范美观的流程图。

---

### 3. 直接从 CSV 绘制快速图表

`fig_kit.py` 提供了直观的命令行界面，无需编写代码即可快速出图：

```bash
python scripts/fig_kit.py plot --csv data.csv --x year --y rate --yerr err --kind line \
    --title "围堵率随时间变化" --xlabel "年份" --ylabel "围堵率 / %" \
    --claim "围堵率逐年上升" --source "data.csv" --out figures/fig1
```

---

## 🤖 在各种 AI Agent 中作为 Skill 安装

本套件遵循开放的 Agent Skill 规范，只需将本仓库放置到对应 Agent 的技能目录即可被大语言模型自动识别与调用：

### 1. DeepSeek Shell (DSH)
直接将本目录复制或软链接至用户技能目录：
```bash
# Windows
xcopy /E /I cumcm-figure "%USERPROFILE%\.dsh\skills\cumcm-figure"
# Linux / macOS
cp -r cumcm-figure ~/.dsh/skills/cumcm-figure
```

### 2. Google Antigravity (AGY)
放入 Antigravity 全局用户配置：
```bash
# Windows
xcopy /E /I cumcm-figure "%USERPROFILE%\.gemini\config\skills\cumcm-figure"
# Linux / macOS
cp -r cumcm-figure ~/.gemini/config/skills/cumcm-figure
```

### 3. 项目级接入（Claude Code、Cursor、Windsurf 等）
在任何建模项目的根目录下创建 `.agents/skills/` 目录并将本仓库放入：
```bash
mkdir -p .agents/skills
cp -r /path/to/cumcm-figure .agents/skills/cumcm-figure
```
当你在提示词中提出：*“帮我绘制符合数模论文规范的对比图”*、*“对模型的敏感性进行可视化”* 或 *“进行科研绘图并导出”* 时，Agent 会自动遵循 `SKILL.md` 的规范调用底座出图。

---

## 📋 论文写作排版增强配置 (`references/`)

- [图表规范与 QA 检查清单](references/figure-standards.md)
- [图表预设族 API 细节](references/figure-recipes.md)
- [figures4papers / Nature 级学术视觉适配器](references/figures4papers-adapter.md)
- [CUMCM 中文长文写作与版式规范 (25-30页标准合同)](references/paper-writing-profile.md)

---

## 📄 开源许可证

本项目采用 [MIT License](LICENSE) 开源。
