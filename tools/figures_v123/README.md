# v1.23 图件

沿用已确认的 B 版配色。25 张图均由代码生成，题名交由论文图注承载，不设置说明性页脚。`source_data` 保存绘图用数据与证据记录。

在 paper 目录依次运行：

```powershell
python tools/figures_v123/approved_designs.py
python tools/figures_v123/concepts.py
python tools/figures_v123/components_mechanism.py
python tools/figures_v123/q2_charts.py
python tools/figures_v123/q3_figures.py
```

依赖 matplotlib、numpy、Pillow、pyproj。输入均已冻结于 `figures/revisionC/source_data`；`prepare_q3.py` 仅在需要重新核对原始选定方案与第四问任务时运行。

第三问使用 Q3-C4（原 Q3-103）的 22 个运输任务、5 个中继任务。图中时间线以实际起飞时刻 3921.040 s 为零点，非准备开始时刻 3411.040 s。裕量分档合计为 1287；最后一档正确计数为 179。附录的 8 段代码保持原样，仅删除非代码材料。

`integrate.py` 为本轮图件与章节替换记录，不是编译依赖。版本化交付仍使用项目的 `makefiles.bat --version 1.N`，不可覆盖已存在的版本。
