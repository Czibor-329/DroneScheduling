# 第四问 fast 数据更新记录

本次仅更新第四问及摘要、路线说明、验证、结论、附录中关联的第四问内容。第三问正文未修改，正文明确区分新旧输入。

交付：paper/output/main_v1.40.pdf（55页），正文8.5节新增“分组工作量差异与缺口分析”。

source_report.md 为用户报告原文；report_data.json 为明确转录的数据；arithmetic_checks.json 为工作量占比、CV、极差及资源合计检查；delivery_checks.json 为编译、视觉预览一致性和第三问未变检查。新分区图通过 paper/tools/render_q4_partitions.py 读取转录数据绘制。

原报告链接的 task3_shared_site_search、task4_from_q3_fast 和敏感性明细没有提供到当前仓库。未运行新版求解或独立通信认证，论文已区分来源报告记载和本次算术核对。历史求解归档未改写。

重点结果：两组主组工作量占97.19%，为另一组34.63倍；缺口1架C型机。三组CV更高，缺口增加为B/C运输机和中继机各1架。CV上限0.35时，两组、三组最少缺口分别为7、12件；阈值为偏好对照，不是题面约束。
