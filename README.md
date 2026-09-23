# 2026 华为杯研究生数学建模竞赛 LaTeX 模板

当前目录已按“论文源码 / 模板资源 / 编译缓存 / 最终输出”分开：

```text
paper/
├─ src/
│  ├─ main.tex          # 唯一论文入口，日常主要编辑此文件
│  └─ reference.bib     # 论文参考文献
├─ template/            # 通常不用修改
│  ├─ gmcmthesis.cls
│  ├─ gmcm.bst
│  └─ figures/
├─ build/               # 编译缓存，自动生成并被 Git 忽略
├─ output/
│  ├─ flood_solution.pdf # 最近一次编译结果
│  └─ main_v1.x.pdf    # 按版本保存的论文 PDF
└─ makefiles.bat        # Windows 一键构建脚本
```

## 编译

在 `paper/` 目录运行（下一版示例版本号为 1.8）：

```powershell
.\makefiles.bat --version 1.8
```

脚本使用 XeLaTeX 编译 `src/main.tex`。`.aux`、`.log`、`.xdv` 等文件进入 `build/`；当前 PDF 为 `output/main_v1.7.pdf`，下一版示例命令将生成 `output/main_v1.8.pdf`。已有版本不会被覆盖。仅运行 `.\makefiles.bat` 时只更新 `output/flood_solution.pdf`，用于编译检查。

## 编辑论文

通常只需修改 `src/main.tex`。参赛信息位于文件开头附近：

```tex
\title{论文题目}
\baominghao{正式队伍编号}
\schoolname{学校名称}
\membera{成员一}
\memberb{成员二}
\memberc{成员三}
```

模板类、参考文献样式和固定图片都在 `template/`。如果需要添加参考文献，编辑 `src/reference.bib`；论文图片可以放入 `template/figures/`，并在正文中引用。

## 说明

本项目是 2026 华为杯研究生数学建模竞赛的非官方 LaTeX 适配模板。参赛时请以组委会最新要求为准。

- [2026 年官方论文格式规范](https://cpipc.acge.org.cn/sysFile/downFile.do?fileId=97a93e3a9e074738aea95eea986508f2)
- [2026 年官方论文模板](https://cpipc.acge.org.cn/sysFile/downFile.do?fileId=a730b312331e492baad17b248bad6b51)
- [中国研究生创新实践系列大赛官网](https://cpipc.acge.org.cn/)
