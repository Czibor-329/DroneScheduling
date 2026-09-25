# 论文 LaTeX 源码

## 编译

在项目根目录运行：

```powershell
.\makefiles.bat --version 1.N
```

脚本使用 XeLaTeX 编译 `src/main.tex`，并将 `.aux`、`.log`、`.xdv` 等缓存写入 `build/`。已有版本不会被覆盖。只运行 `.\makefiles.bat` 时生成 `output/flood_solution.pdf`，用于日常预览。

## 文件结构

`src/main.tex` 是唯一编译入口，只负责模板设置和按顺序引入内容。正文按论文的 `\section` 编号拆分，表格内容集中放在 `src/tables/`。

```text
paper/
├─ src/
│  ├─ main.tex           # 编译入口：模板、版式设置与各文件的引用顺序
│  ├─ abstract.tex       # 摘要与关键词
│  ├─ section1.tex       # 问题重述与总体思路
│  ├─ section2.tex       # 模型假设与主要符号
│  ├─ section3.tex       # 数据预处理、航段几何与时间能量模型
│  ├─ section4.tex       # 问题一：安全载荷与最少架次组批
│  ├─ section5.tex       # 问题二：多点运输与共享电池调度
│  ├─ section6.tex       # 问题三：连续通信与中继联合调度
│  ├─ section7.tex       # 问题四：固定任务分区与资源配置
│  ├─ section8.tex       # 原第九章存档，不再编入正文
│  ├─ section9.tex       # 模型评价与结论（现第九章，一页）
│  ├─ reference.tex      # 参考文献条目
│  ├─ appendix.tex       # 完整执行表与复现说明
│  └─ tables/            # 各张独立表格的 tabular 内容
│     └─ table_*.tex
├─ figures/              # 正文引用的 PDF/PNG 图
├─ template/             # 论文类文件和模板资源
├─ build/                # 编译缓存，自动生成并被 Git 忽略
├─ output/               # 版本化 PDF；flood_solution.pdf 为日常预览
└─ makefiles.bat         # Windows 编译脚本
```

表格标题、编号及引用保留在相应的 `section*.tex` 或 `appendix.tex` 中，`tables/table_*.tex` 只保存表体。



