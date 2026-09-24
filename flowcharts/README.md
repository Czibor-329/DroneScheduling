# 论文流程图的 draw.io 源码

这些 `.drawio` 文件是未压缩的原生 draw.io XML，节点文字和连线均可编辑。用 diagrams.net / draw.io 的“文件 → 打开”选择文件即可；`all-flowcharts.drawio` 包含三张图，每张图各占一个页面。

| 论文位置 | 图题或说明 | 单图文件 |
| --- | --- | --- |
| `paper/src/section1.tex`，`fig:roadmap` | 数据处理、四问任务、求解方法与结果核验 | `fig-roadmap.drawio` |
| `paper/src/section4.tex`，问题分析部分 | 问题一计算流程：由航段数据到最少架次证明 | `fig-q1-flow.drawio` |
| `paper/src/section5.tex`，`fig:q2-flow` | 问题二从货箱到可执行调度的求解流程 | `fig-q2-flow.drawio` |

总体路线图可运行 `generate_roadmap.py` 重新生成：它同时更新 `fig-roadmap.drawio`、`all-flowcharts.drawio` 的第一页，以及论文插图 `paper/figures/roadmap.pdf`。脚本使用 ReportLab，生成的 PDF 保留矢量文字和线条。其余两张 draw.io 图保持独立编辑。本文的航段几何示意图和通信链路结构图不在此清单中。
