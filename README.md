# 数模论文

本目录在原仓库 [26年华为杯数学建模Latex模板](https://github.com/1SPECOO/Huawei_Cup_2026_Mathematical_Modeling_latex) 的基础上整理，用于编译《山区无人机运输与通信协同优化》论文。

## 编译

在 `paper/` 目录运行：

```powershell
.\makefiles.bat --version 1.N
```

## 文件结构

```text
paper/
├─ src/
│  ├─ main.tex           # 唯一编译入口
│  ├─ abstract.tex       # 摘要与关键词
│  ├─ section1.tex       # 问题重述与总体思路
│  ├─ section2.tex       # 模型假设与主要符号
│  ├─ section3.tex       # 数据预处理、航段几何与时间能量模型
│  ├─ section4.tex       # 问题一：安全载荷与最少架次组批
│  ├─ section5.tex       # 问题二：多点运输与共享电池调度
│  ├─ section6.tex       # 问题三：连续通信与中继联合调度
│  ├─ section7.tex       # 问题四：固定任务分区与资源配置
│  ├─ section9.tex       # 模型评价与结论
│  ├─ reference.tex      # 参考文献
│  ├─ appendix.tex       # 关键程序与复现说明
│  ├─ figures/           # 论文内嵌流程图样式
│  └─ tables/            # 独立表格内容
├─ figures/              # 正文引用的中文命名 PDF 图件
├─ template/             # 论文类文件与官方模板资源
├─ build/                # 编译缓存
├─ output/               # 版本化 PDF 与日常预览
├─ makefiles.bat         # Windows 编译脚本
└─ README.md
```

`src/main.tex` 负责模板设置并按顺序引入各章节。表格标题、编号和引用保留在相应章节或附录中，`src/tables/` 仅保存表体。正文图件统一直接存放在 `figures/` 下，并使用中文文件名。
