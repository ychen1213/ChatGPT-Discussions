# 三种 Mark 的高度扫描、PH 四色 WQ 与材料参数反演

[下载完整离线教学包（约 12 MB）](https://raw.githubusercontent.com/ychen1213/ChatGPT-Discussions/main/3D-Geometry/2026-12-24_Mark-WQ_Kodiak-nk-inversion/PH-WQ-training/Mark-PH-完整离线教学包.zip) · [原始研究计划](../README.md) · [复算与数据说明](PH-kit/README.md)

这套练习从一个常见的量测问题出发。仿真与 inline 的 WQ 趋势一致，绝对值却相差很大。通过比较 BF Polar、BF Segment 和斜向分段普通 Mark，先检验共同刻深能解释多少偏差，再检查折射率、消光系数、膜厚和机台增益能否彼此区分。

## 推荐阅读顺序

| 材料 | 阅读版 | 可编辑版 |
|---|---|---|
| 03 · 图解实习，20 页。先用一个完整案例走通数据处理与独立验证 | [PDF](03-三种Mark反演图解实习.pdf) | [Word](03-三种Mark反演图解实习.docx) |
| 01 · 理论教材，21 页。光学原理、高度等效性、参数可辨识性 | [PDF](01-Mark高度扫描与材料反演教材.pdf) | [Word](01-Mark高度扫描与材料反演教材.docx) |
| 02 · 实施计划，18 页。任务分工、扫描矩阵、误差检查和验收 | [PDF](02-PH四色WQ反演实施计划书.pdf) | [Word](02-PH四色WQ反演实施计划书.docx) |

**交互实习**　解压后在本地浏览器打开 [04-PH反演交互实习.html](04-PH反演交互实习.html)。无需联网。依次选择默认库值、仅调刻深、训练最优，再切换留出的标记，对照图解实习第 13 至 17 页。GitHub 文件页只显示源码，单独使用时请下载原始文件。

## 数据和复算

- [原始 RCWA 表](PH-kit/case/rcwa.csv)含 450 次四色计算，共 1,800 行。[合成 PH 读数](PH-kit/case/results/observations.csv)含 4 批、8 片晶圆和 2,592 条记录。
- [125 组仿真候选](PH-kit/case/results/grid.csv) · [留出预测指标](PH-kit/case/results/metrics.csv) · [数值收敛对照](PH-kit/case/results/convergence.csv) · [误判实验](PH-kit/case/injection.csv)
- [单一 BF Polar 高度扫描](PH-kit/evidence/polar/) · [分析脚本与操作说明](PH-kit/) · [现场空白模板](PH-kit/templates/)
- [教材插图](教材图/) · [案例插图](案例图/) · [计划书插图](计划书图/)

本目录保留[原始压缩包](Mark-PH-完整离线教学包.zip)和全部 141 个展开文件。[校验清单](校验清单.txt)提供其中 139 个内容文件的 SHA-256，不含起读说明和清单本身。

压缩包 SHA-256 为 `cb472a062c48fc7cbbc703248064c968288ff2828f974534b053908de6d246e3`。

## 使用边界

示例结构使用 Meridian 执行电磁计算，量测由模型加上预设漂移和噪声生成。数据不包含公司实测值。固定截断下的练习结果只供研究方法验证，不能据此确定 Kodiak 的真实光学常数。使用现成结果可以离线复算主案例，完整重跑电磁求解另需 Meridian 工程及其运行环境。
