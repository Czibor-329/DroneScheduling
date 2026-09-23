# LaTeX 模板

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

```powershell
.\makefiles.bat --version 1.8
```

脚本使用 XeLaTeX 编译 `src/main.tex`。`.aux`、`.log`、`.xdv` 等文件进入 `build/`；当前 PDF 为 `output/main_v1.7.pdf`，下一版示例命令将生成 `output/main_v1.8.pdf`。已有版本不会被覆盖。仅运行 `.\makefiles.bat` 时只更新 `output/flood_solution.pdf`，用于编译检查。
