# Kodiak 膜堆与三种 Mark 的四色 WQ 偏差

[**下载完整归档 ZIP**](https://github.com/ychen1213/ChatGPT-Discussions/raw/refs/heads/main/Mark-WQ-Kodiak-Research/Mark-WQ-Kodiak-Research.zip)　·　[**在线阅读图文回复**](阅读版.md)　·　[**查看 8 页 PDF**](WQ-evidence/WQ-evidence.pdf)

当 TEM 重建的三维 Mark 与实际结构接近，四色 WQ 的趋势大致一致，绝对值却相差很大，如何判断偏差来自吸收层光学常数、界面起伏、几何误差还是机台响应？本次研究结合公开专利、论文和三种教学结构的 RCWA 计算，给出可以用 PH 逐点 WQ 检验的假设。

## 回复与原始成果

| 文件 | 阅读说明 |
|---|---|
| [完整回复原文](原文.md) | 逐字保留当时的十节回复，包括本地路径、公式、引文链接与末尾上传状态说明。 |
| [GitHub 阅读版](阅读版.md) | 仅将原文中的本地链接改为相对路径，并转换数学公式分隔符。 |
| [研究笔记 Markdown](WQ-evidence/研究笔记.md) · [PDF](WQ-evidence/WQ-evidence.pdf) | 公开资料的原文链接、关键图表位置、教学试验、现场诊断流程和复算说明。 |
| [原始研究包](WQ-evidence.zip) · [展开的 15 个文件](WQ-evidence/) | 原包按原样保留，含 2 份文档、2 张图、6 个 CSV 和 5 份 Python 脚本。 |
| [SHA-256 校验清单](SHA256SUMS.txt) | 用于核对原文、阅读版、原始研究包及其展开文件和目录说明。 |

原文末尾的上传说明保留了回复生成时的状态。需要离线保存回复及全部研究成果时，请使用页面顶部的完整归档。

## 两组主要对照

**界面起伏**　保持平均膜厚和光学常数不变，只改变吸收层和光刻胶之间的周期性高差。[252 行计算结果](WQ-evidence/interface.csv) · [计算脚本](WQ-evidence/interface.py)

![三种 Mark 的 WQ 随界面高差变化](WQ-evidence/relief.png)

**跨 Mark 比值**　比较吸收、刻深和界面变化对结构间 WQ 比值的影响。[比值表](WQ-evidence/contrasts.csv) · [共同倍率和吸收的竞争模型](WQ-evidence/mimic.csv) · [提高截断阶数后的复核](WQ-evidence/mimic_check.csv)

![三组物理扰动对两个跨结构比值的影响](WQ-evidence/contrast.png)

上述数值来自教学结构的计算。研究没有使用公司逐点量测或 TEM 原件。实际 Kodiak 的光学常数仍需独立验证。重新运行全波仿真所需的两份工程和设置见研究笔记第 8 页。
