# 论文流程图的 draw.io 源码

这些 `.drawio` 文件是未压缩的原生 draw.io XML，节点文字和连线均可编辑。用 diagrams.net / draw.io 的“文件 → 打开”选择文件即可；`all-flowcharts.drawio` 包含三张图，每张图各占一个页面。

| 论文位置 | 图题或说明 | 单图文件 |
| --- | --- | --- |
| `paper/src/section1.tex`，`fig:roadmap` | 统一地理量驱动的四问递进技术路线 | `fig-roadmap.drawio` |
| `paper/src/section4.tex`，问题分析部分 | 问题一计算流程：由航段数据到最少架次证明 | `fig-q1-flow.drawio` |
| `paper/src/section5.tex`，`fig:q2-flow` | 问题二从货箱到可执行调度的求解流程 | `fig-q2-flow.drawio` |

运行 `py generate_drawio.py` 可从脚本重新生成所有 `.drawio` 文件。本文的航段几何示意图和通信链路结构图不是流程图，因此不在此清单中。
